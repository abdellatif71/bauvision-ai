import enum


class AiAnalysisStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    done = "done"
    failed = "failed"


class PrioritySuggestion(str, enum.Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"


class DefectStatus(str, enum.Enum):
    neu = "neu"
    in_pruefung = "in_pruefung"
    bestaetigt = "bestaetigt"
    zur_nachpruefung = "zur_nachpruefung"
    behoben = "behoben"
    abgeschlossen = "abgeschlossen"


class TranscriptStatus(str, enum.Enum):
    pending = "pending"
    done = "done"
    failed = "failed"


class ReportStatus(str, enum.Enum):
    draft = "draft"
    in_review = "in_review"
    approved = "approved"
    exported = "exported"


class AiJobType(str, enum.Enum):
    image_analysis = "image_analysis"
    transcription = "transcription"
    extraction = "extraction"
    report = "report"


class AiJobStatus(str, enum.Enum):
    queued = "queued"
    running = "running"
    done = "done"
    failed = "failed"
