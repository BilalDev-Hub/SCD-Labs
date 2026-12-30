"""Hybrid AI Timetable Assistant (Gemini / OpenAI-compatible API + Offline NLP/Optimizer fallback).

AI Correctness Rule (Lab 12 Section 6):
- AI never silently modifies or overwrites an approved timetable.
- Every AI proposal is validated by TimetableValidator before presentation.
- Changes are applied only after explicit user confirmation and zero conflicts.
"""

from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Any, Optional

from .classroom import Classroom
from .course import Course
from .instructor import Instructor
from .scheduler import Scheduler, TimetableValidator
from .timetable import Conflict, TimeSlot, Timetable, TimetableEntry, ValidationResult


@dataclass
class AIProposal:
    """Structured timetable change proposal produced by the AI assistant."""

    source: str
    action: str
    summary: str
    explanation: str
    entry_id: str = ""
    original_entry: Optional[TimetableEntry] = None
    proposed_slot_id: Optional[str] = None
    proposed_room_number: Optional[str] = None
    proposed_instructor_id: Optional[str] = None
    conflicts: list[Conflict] = field(default_factory=list)
    is_valid: bool = False


class AIAssistant:
    """Proposes timetable edits/optimizations via LLM API or offline smart engine."""

    def __init__(
        self,
        provider: str = "auto",
        api_key: str = "",
        model: str = "",
        base_url: str = "",
    ) -> None:
        self.provider = (provider or "auto").strip().lower()
        self.api_key = (api_key or "").strip()
        self.model = (model or "").strip()
        self.base_url = (base_url or "").strip().rstrip("/")

    def _resolve_provider(self) -> tuple[str, str]:
        if self.provider == "offline":
            return ("offline", "")
        if self.provider == "gemini":
            key = self.api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
            return ("gemini", key)
        if self.provider == "openai":
            key = self.api_key or os.environ.get("OPENAI_API_KEY") or ""
            return ("openai", key)
        # auto mode
        if self.api_key:
            return ("gemini", self.api_key)
        gemini_env = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if gemini_env:
            return ("gemini", gemini_env)
        openai_env = os.environ.get("OPENAI_API_KEY")
        if openai_env:
            return ("openai", openai_env)
        return ("offline", "")

    def propose_change(
        self,
        request_text: str,
        timetable: Timetable,
        context: dict[str, Any],
        validator: TimetableValidator,
    ) -> AIProposal:
        """Interpret a natural-language request and return a validated AIProposal."""
        cleaned = request_text.strip()
        if not cleaned:
            return AIProposal(
                source="offline",
                action="none",
                summary="Empty request",
                explanation="Please enter a natural-language timetable modification or optimization request.",
                conflicts=[Conflict("Input Error", "Request text cannot be empty.", [])],
                is_valid=False,
            )

        if not timetable.entries:
            return AIProposal(
                source="offline",
                action="none",
                summary="No timetable generated",
                explanation="Generate a weekly timetable before asking the AI assistant to modify or optimize it.",
                conflicts=[Conflict("Input Error", "The current timetable has no scheduled entries.", [])],
                is_valid=False,
            )

        active_provider, key = self._resolve_provider()
        fallback_note = ""

        if active_provider in ("gemini", "openai"):
            if not key and not (active_provider == "openai" and self.base_url):
                if self.provider == "auto":
                    fallback_note = " (No API key configured; used offline smart assistant.)"
                else:
                    return AIProposal(
                        source=active_provider,
                        action="none",
                        summary="Missing API key",
                        explanation=f"Please enter an API key for '{active_provider}' or switch to Offline Smart Assistant.",
                        conflicts=[Conflict("Configuration Error", f"Missing API key for provider '{active_provider}'.", [])],
                        is_valid=False,
                    )
            else:
                try:
                    proposal = self._call_llm_provider(active_provider, key, cleaned, timetable, context)
                    self.validate_proposal(proposal, timetable, validator, context)
                    return proposal
                except Exception as exc:
                    if self.provider != "auto":
                        return AIProposal(
                            source=active_provider,
                            action="none",
                            summary="API request failed",
                            explanation=f"Could not get a valid response from {active_provider}: {exc}",
                            conflicts=[Conflict("API Error", str(exc), [])],
                            is_valid=False,
                        )
                    fallback_note = f" (LLM API unavailable: {exc}; fell back to offline smart assistant.)"

        proposal = self._offline_propose(cleaned, timetable, context, validator)
        if fallback_note:
            proposal.explanation += fallback_note
        self.validate_proposal(proposal, timetable, validator, context)
        return proposal

    def validate_proposal(
        self,
        proposal: AIProposal,
        timetable: Timetable,
        validator: TimetableValidator,
        context: dict[str, Any],
    ) -> list[Conflict]:
        """Always validate a proposal using the application's TimetableValidator."""
        if not proposal.entry_id:
            if not proposal.conflicts:
                proposal.conflicts = [Conflict("Proposal Error", "Proposal did not specify a timetable entry ID.", [])]
            proposal.is_valid = False
            return proposal.conflicts

        existing = timetable.get_entry(proposal.entry_id)
        if existing is None:
            proposal.conflicts = [Conflict("Entry Not Found", f"Entry '{proposal.entry_id}' does not exist.", [proposal.entry_id])]
            proposal.is_valid = False
            return proposal.conflicts

        proposal.original_entry = TimetableEntry(**existing.to_dict())
        candidate = TimetableEntry(
            entry_id=existing.entry_id,
            course_code=existing.course_code,
            instructor_id=proposal.proposed_instructor_id or existing.instructor_id,
            room_number=proposal.proposed_room_number or existing.room_number,
            section_id=existing.section_id,
            slot_id=proposal.proposed_slot_id or existing.slot_id,
        )
        conflicts = validator.validate_entry(candidate, timetable.entries, context)
        proposal.conflicts = conflicts
        proposal.is_valid = len(conflicts) == 0
        return conflicts

    def apply_confirmed_proposal(
        self,
        proposal: AIProposal,
        timetable: Timetable,
        scheduler: Scheduler,
    ) -> ValidationResult:
        """Apply an AI proposal only after user confirmation and fresh constraint validation."""
        if not proposal.entry_id:
            return ValidationResult(
                is_valid=False,
                conflicts=[Conflict("Proposal Error", "No valid entry to modify.", [])],
            )
        return scheduler.apply_edit(
            timetable=timetable,
            entry_id=proposal.entry_id,
            new_slot_id=proposal.proposed_slot_id,
            new_room_number=proposal.proposed_room_number,
            new_instructor_id=proposal.proposed_instructor_id,
        )

    # ------------------------------------------------------------------
    # LLM API integrations (stdlib urllib only)
    # ------------------------------------------------------------------

    def _build_llm_prompt(self, request_text: str, timetable: Timetable, context: dict[str, Any]) -> str:
        slots: dict[str, TimeSlot] = context["time_slots"]
        rooms: dict[str, Classroom] = context["classrooms"]
        instructors: dict[str, Instructor] = context["instructors"]

        payload = {
            "entries": [e.to_dict() for e in timetable.entries],
            "time_slots": [s.to_dict() for s in slots.values()],
            "classrooms": [r.to_dict() for r in rooms.values()],
            "instructors": [
                {"instructor_id": i.instructor_id, "name": i.name, "available_slots": i.available_slots}
                for i in instructors.values()
                if i.assigned_courses or any(e.instructor_id == i.instructor_id for e in timetable.entries)
            ],
        }
        return (
            "You are a university timetable assistant. Given the current timetable JSON and a user request, "
            "propose ONE single entry modification (move slot, change room, or change instructor). "
            "Respond ONLY with a valid JSON object using exactly these keys:\n"
            '{"action": "move_entry"|"optimize_entry", "entry_id": "E-001", '
            '"proposed_slot_id": "THU-1" or null, "proposed_room_number": "R-301" or null, '
            '"proposed_instructor_id": "INS-10" or null, "summary": "short title", "explanation": "reason"}.\n\n'
            f"User request: {request_text}\n\n"
            f"Timetable context:\n{json.dumps(payload)}"
        )

    def _extract_json_object(self, text: str) -> dict[str, Any]:
        cleaned = text.strip()
        fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.S)
        if fence_match:
            cleaned = fence_match.group(1)
        else:
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1 and end > start:
                cleaned = cleaned[start : end + 1]
        return json.loads(cleaned)

    def _call_llm_provider(
        self,
        provider: str,
        api_key: str,
        request_text: str,
        timetable: Timetable,
        context: dict[str, Any],
    ) -> AIProposal:
        prompt = self._build_llm_prompt(request_text, timetable, context)
        if provider == "gemini":
            model_name = self.model or "gemini-2.0-flash"
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
            body = json.dumps({
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {"temperature": 0.1},
            }).encode("utf-8")
            req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
            raw_text = resp_data["candidates"][0]["content"]["parts"][0]["text"]
        else:
            base = self.base_url or "https://api.openai.com/v1"
            url = f"{base}/chat/completions"
            model_name = self.model or "gpt-4o-mini"
            body = json.dumps({
                "model": model_name,
                "temperature": 0.1,
                "messages": [
                    {"role": "system", "content": "Return only valid JSON."},
                    {"role": "user", "content": prompt},
                ],
            }).encode("utf-8")
            headers = {"Content-Type": "application/json"}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            req = urllib.request.Request(url, data=body, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                resp_data = json.loads(resp.read().decode("utf-8"))
            raw_text = resp_data["choices"][0]["message"]["content"]

        parsed = self._extract_json_object(raw_text)
        return AIProposal(
            source=provider,
            action=str(parsed.get("action") or "move_entry"),
            summary=str(parsed.get("summary") or "AI-proposed timetable change"),
            explanation=str(parsed.get("explanation") or "Proposed by AI service."),
            entry_id=str(parsed.get("entry_id") or "").strip(),
            proposed_slot_id=str(parsed["proposed_slot_id"]).strip() if parsed.get("proposed_slot_id") else None,
            proposed_room_number=str(parsed["proposed_room_number"]).strip() if parsed.get("proposed_room_number") else None,
            proposed_instructor_id=str(parsed["proposed_instructor_id"]).strip() if parsed.get("proposed_instructor_id") else None,
        )

    # ------------------------------------------------------------------
    # Offline Smart NLP Parser & Gap-Reduction Optimizer
    # ------------------------------------------------------------------

    def _offline_propose(
        self,
        request_text: str,
        timetable: Timetable,
        context: dict[str, Any],
        validator: TimetableValidator,
    ) -> AIProposal:
        lower = request_text.lower()
        slots: dict[str, TimeSlot] = context["time_slots"]
        rooms: dict[str, Classroom] = context["classrooms"]
        instructors: dict[str, Instructor] = context["instructors"]
        courses_by_key: dict[tuple[str, str], Course] = context["courses_by_key"]
        working_days: list[str] = context.get("working_days", [])

        # Detect optimization / gap-reduction intent
        if any(word in lower for word in ("optimize", "optimise", "gap", "gaps", "compact", "reduce idle")):
            target_section = self._detect_section(lower, timetable)
            return self._offline_optimize_gaps(target_section, timetable, context, validator)

        # Detect target entry
        entry = self._detect_entry(request_text, timetable, courses_by_key, slots)
        if entry is None:
            return AIProposal(
                source="offline",
                action="none",
                summary="Could not identify class",
                explanation=(
                    "Specify a course code (e.g., CSE-301, CNS-302, CSE-301P) or entry ID (e.g., E-001), "
                    "optionally with section (e.g., BS-SE-6A)."
                ),
                conflicts=[Conflict("Parse Error", "No matching timetable entry found in request.", [])],
                is_valid=False,
            )

        # Detect proposed classroom
        target_room = self._detect_room(lower, rooms)
        # Detect proposed instructor (only when user explicitly mentions instructor change or name)
        target_instructor = self._detect_instructor(lower, instructors, entry)
        # Detect proposed slot (explicit slot ID, exact time, or day + morning/afternoon)
        target_slot, slot_hint_found = self._detect_target_slot(
            request_text, entry, timetable, slots, working_days, validator, context
        )

        if target_room is None and target_instructor is None and not slot_hint_found:
            return AIProposal(
                source="offline",
                action="none",
                summary="No target change detected",
                explanation="Specify a target day/time (e.g., 'Thursday morning', 'MON-3', '10:30'), room (e.g., 'R-303'), or instructor.",
                entry_id=entry.entry_id,
                original_entry=TimetableEntry(**entry.to_dict()),
                conflicts=[Conflict("Parse Error", "Could not determine what change to propose.", [entry.entry_id])],
                is_valid=False,
            )

        # Build explanation & summary
        changes: list[str] = []
        if target_slot and target_slot != entry.slot_id:
            old_s = slots.get(entry.slot_id)
            new_s = slots.get(target_slot)
            old_lbl = f"{old_s.day} {old_s.time_label} ({old_s.slot_id})" if old_s else entry.slot_id
            new_lbl = f"{new_s.day} {new_s.time_label} ({new_s.slot_id})" if new_s else target_slot
            changes.append(f"slot {old_lbl} -> {new_lbl}")
        if target_room and target_room != entry.room_number:
            changes.append(f"room {entry.room_number} -> {target_room}")
        if target_instructor and target_instructor != entry.instructor_id:
            changes.append(f"instructor {entry.instructor_id} -> {target_instructor}")

        summary = f"Update {entry.course_code} ({entry.section_id}) [{entry.entry_id}]"
        if changes:
            explanation = "Interpreted request to update " + ", ".join(changes) + "."
        else:
            explanation = f"Entry {entry.entry_id} already matches the requested assignment."

        return AIProposal(
            source="offline",
            action="move_entry",
            summary=summary,
            explanation=explanation,
            entry_id=entry.entry_id,
            original_entry=TimetableEntry(**entry.to_dict()),
            proposed_slot_id=target_slot or entry.slot_id,
            proposed_room_number=target_room or entry.room_number,
            proposed_instructor_id=target_instructor or entry.instructor_id,
        )

    def _detect_section(self, lower_text: str, timetable: Timetable) -> Optional[str]:
        sections = sorted({e.section_id for e in timetable.entries}, key=len, reverse=True)
        for sec in sections:
            if sec.lower() in lower_text:
                return sec
        return None

    def _detect_entry(
        self,
        text: str,
        timetable: Timetable,
        courses_by_key: dict[tuple[str, str], Course],
        slots: dict[str, TimeSlot],
    ) -> Optional[TimetableEntry]:
        lower = text.lower()
        # 1. Exact entry ID
        entry_match = re.search(r"\b(E-\d{3})\b", text, re.I)
        if entry_match:
            found = timetable.get_entry(entry_match.group(1).upper())
            if found:
                return found

        section_filter = self._detect_section(lower, timetable)
        candidates = [e for e in timetable.entries if not section_filter or e.section_id == section_filter]

        # 2. Course code (longest first so CSE-301P matches before CSE-301)
        codes = sorted({e.course_code for e in candidates}, key=len, reverse=True)
        matched_entries: list[TimetableEntry] = []
        for code in codes:
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(code.lower())}(?![A-Za-z0-9])", lower):
                matched_entries = [e for e in candidates if e.course_code.lower() == code.lower()]
                break

        # 3. Course title keywords if code wasn't matched
        if not matched_entries:
            best_score = 0
            best_code = None
            for (code, sec_id), course in courses_by_key.items():
                if section_filter and sec_id != section_filter:
                    continue
                words = [w for w in re.findall(r"[a-z]+", course.title.lower()) if len(w) > 3 and w not in ("and", "the", "for", "with")]
                score = sum(1 for w in words if w in lower)
                if "lab" in lower and course.requires_lab:
                    score += 2
                elif "lab" not in lower and course.requires_lab and score > 0:
                    score -= 1
                if score > best_score:
                    best_score = score
                    best_code = code
            if best_code:
                matched_entries = [e for e in candidates if e.course_code == best_code]

        if not matched_entries:
            return None

        # Prefer matching a source day if user wrote "from Monday to Thursday"
        from_match = re.search(r"from\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)", lower)
        if from_match:
            src_day = from_match.group(1)
            for e in matched_entries:
                slot = slots.get(e.slot_id)
                if slot and slot.day.lower() == src_day:
                    return e

        return matched_entries[0]

    def _detect_room(self, lower_text: str, rooms: dict[str, Classroom]) -> Optional[str]:
        for room_num in sorted(rooms.keys(), key=len, reverse=True):
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(room_num.lower())}(?![A-Za-z0-9])", lower_text):
                return room_num
        return None

    def _detect_instructor(
        self,
        lower_text: str,
        instructors: dict[str, Instructor],
        entry: TimetableEntry,
    ) -> Optional[str]:
        for iid, ins in sorted(instructors.items(), key=lambda kv: len(kv[0]), reverse=True):
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(iid.lower())}(?![A-Za-z0-9])", lower_text):
                return iid
        if any(w in lower_text for w in ("instructor", "teacher", "professor", "faculty", "by ", "assign ")):
            for iid, ins in instructors.items():
                last_parts = [p for p in re.findall(r"[a-z]+", ins.name.lower()) if len(p) >= 4 and p not in ("engr", "syed", "muhammad", "ahmed", "khan")]
                if ins.name.lower() in lower_text:
                    return iid
                if len(last_parts) >= 2 and all(p in lower_text for p in last_parts[:2]):
                    return iid
        return None

    def _detect_target_slot(
        self,
        text: str,
        entry: TimetableEntry,
        timetable: Timetable,
        slots: dict[str, TimeSlot],
        working_days: list[str],
        validator: TimetableValidator,
        context: dict[str, Any],
    ) -> tuple[Optional[str], bool]:
        lower = text.lower()

        # 1. Explicit slot ID (e.g., THU-2)
        for sid in sorted(slots.keys(), key=len, reverse=True):
            if re.search(rf"(?<![A-Za-z0-9]){re.escape(sid.lower())}(?![A-Za-z0-9])", lower):
                return (sid, True)

        # Remove "from <day>" phrase so we detect the destination day
        dest_lower = re.sub(r"from\s+(monday|tuesday|wednesday|thursday|friday|saturday|sunday)\s*(?:morning|afternoon)?", " ", lower)
        day_candidates = [d for d in working_days] + ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]
        target_day: Optional[str] = None
        for d in dict.fromkeys(day_candidates):
            if re.search(rf"\b{re.escape(d.lower())}\b", dest_lower):
                target_day = d.lower()
                break

        time_match = re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", dest_lower)
        exact_time = f"{int(time_match.group(1)):02d}:{time_match.group(2)}" if time_match else None
        wants_morning = "morning" in dest_lower
        wants_afternoon = "afternoon" in dest_lower or "evening" in dest_lower

        if not (target_day or exact_time or wants_morning or wants_afternoon):
            return (None, False)

        # Filter matching candidate slots
        matching_slots = list(slots.values())
        if target_day:
            matching_slots = [s for s in matching_slots if s.day.lower() == target_day]
        if exact_time:
            matching_slots = [s for s in matching_slots if s.start_time == exact_time]
        elif wants_morning:
            matching_slots = [s for s in matching_slots if s.start_minutes < 13 * 60]
        elif wants_afternoon:
            matching_slots = [s for s in matching_slots if s.start_minutes >= 13 * 60]

        matching_slots.sort(key=lambda s: (s.day.lower(), s.start_minutes))
        if not matching_slots:
            return (None, True)

        # Prefer a conflict-free matching slot (different from current slot if possible)
        other_first = [s for s in matching_slots if s.slot_id != entry.slot_id] or matching_slots
        for slot in other_first:
            candidate = TimetableEntry(
                entry_id=entry.entry_id,
                course_code=entry.course_code,
                instructor_id=entry.instructor_id,
                room_number=entry.room_number,
                section_id=entry.section_id,
                slot_id=slot.slot_id,
            )
            if not validator.validate_entry(candidate, timetable.entries, context):
                return (slot.slot_id, True)

        # If none are conflict-free, return the first matching slot so validator clearly reports the conflict!
        return (other_first[0].slot_id, True)

    def _compute_section_gaps(
        self,
        entries: list[TimetableEntry],
        section_id: Optional[str],
        slots: dict[str, TimeSlot],
    ) -> int:
        # Rank distinct time intervals chronologically
        intervals = sorted({(s.start_minutes, s.end_minutes) for s in slots.values()})
        rank_map = {iv: idx for idx, iv in enumerate(intervals)}

        by_sec_day: dict[tuple[str, str], list[int]] = {}
        for e in entries:
            if section_id and e.section_id != section_id:
                continue
            slot = slots.get(e.slot_id)
            if slot is None:
                continue
            rank = rank_map.get((slot.start_minutes, slot.end_minutes), 0)
            by_sec_day.setdefault((e.section_id, slot.day.lower()), []).append(rank)

        total_gaps = 0
        for ranks in by_sec_day.values():
            if len(ranks) < 2:
                continue
            ordered = sorted(ranks)
            for i in range(len(ordered) - 1):
                gap = ordered[i + 1] - ordered[i] - 1
                if gap > 0:
                    total_gaps += gap
        return total_gaps

    def _offline_optimize_gaps(
        self,
        target_section: Optional[str],
        timetable: Timetable,
        context: dict[str, Any],
        validator: TimetableValidator,
    ) -> AIProposal:
        slots: dict[str, TimeSlot] = context["time_slots"]
        current_gaps = self._compute_section_gaps(timetable.entries, target_section, slots)

        best_move: Optional[tuple[int, TimetableEntry, TimeSlot]] = None
        candidates = [e for e in timetable.entries if not target_section or e.section_id == target_section]

        for entry in candidates:
            for slot in slots.values():
                if slot.slot_id == entry.slot_id:
                    continue
                candidate = TimetableEntry(
                    entry_id=entry.entry_id,
                    course_code=entry.course_code,
                    instructor_id=entry.instructor_id,
                    room_number=entry.room_number,
                    section_id=entry.section_id,
                    slot_id=slot.slot_id,
                )
                if validator.validate_entry(candidate, timetable.entries, context):
                    continue
                trial = [candidate if e.entry_id == entry.entry_id else e for e in timetable.entries]
                new_gaps = self._compute_section_gaps(trial, target_section, slots)
                if new_gaps < current_gaps:
                    if best_move is None or new_gaps < best_move[0]:
                        best_move = (new_gaps, entry, slot)

        if best_move is None:
            # Schedule is already compact; propose a safe verification message
            sample_entry = candidates[0] if candidates else timetable.entries[0]
            scope = target_section or "all sections"
            return AIProposal(
                source="offline",
                action="optimize_entry",
                summary=f"Schedule already compact for {scope}",
                explanation=(
                    f"Analyzed idle gaps for {scope} (current gaps: {current_gaps}). "
                    f"No single conflict-free move further reduces idle gaps."
                ),
                entry_id=sample_entry.entry_id,
                original_entry=TimetableEntry(**sample_entry.to_dict()),
                proposed_slot_id=sample_entry.slot_id,
                proposed_room_number=sample_entry.room_number,
                proposed_instructor_id=sample_entry.instructor_id,
            )

        new_gaps, entry, slot = best_move
        old_slot = slots.get(entry.slot_id)
        old_lbl = f"{old_slot.day} {old_slot.time_label}" if old_slot else entry.slot_id
        return AIProposal(
            source="offline",
            action="optimize_entry",
            summary=f"Compact schedule: move {entry.course_code} ({entry.section_id}) [{entry.entry_id}]",
            explanation=(
                f"Moving {entry.course_code} ({entry.section_id}) from {old_lbl} to "
                f"{slot.day} {slot.time_label} reduces idle gaps from {current_gaps} to {new_gaps}."
            ),
            entry_id=entry.entry_id,
            original_entry=TimetableEntry(**entry.to_dict()),
            proposed_slot_id=slot.slot_id,
            proposed_room_number=entry.room_number,
            proposed_instructor_id=entry.instructor_id,
        )
