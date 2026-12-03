from __future__ import annotations

from datetime import date, datetime, timezone
from pathlib import Path
from uuid import uuid4

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.core.config import get_settings


class ReportGenerationService:
    def __init__(self, upload_root: str | Path | None = None) -> None:
        configured_root = Path(upload_root) if upload_root is not None else Path(get_settings().UPLOAD_PATH)
        if not configured_root.is_absolute():
            configured_root = (Path.cwd() / configured_root).resolve()
        self.upload_root = configured_root.resolve()
        self.report_dir = self.upload_root / 'reports'
        self.report_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _string_value(value: object) -> str:
        if value is None:
            return 'Nicht angegeben'
        if hasattr(value, 'value'):
            return str(value.value)
        if isinstance(value, date):
            return value.isoformat()
        return str(value)

    @staticmethod
    def _as_list(value: str | list[str] | None) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return [part.strip() for part in str(value).split(';') if part.strip()]

    @staticmethod
    def _format_project_address(project: object) -> str:
        street = ReportGenerationService._string_value(getattr(project, 'site_street', ''))
        zip_code = ReportGenerationService._string_value(getattr(project, 'site_zip', ''))
        city = ReportGenerationService._string_value(getattr(project, 'site_city', ''))
        country = ReportGenerationService._string_value(getattr(project, 'site_country', ''))
        parts = [street, f'{zip_code} {city}'.strip(), country]
        return ', '.join(part for part in parts if part and part != 'Nicht angegeben')

    def _image_for_report(self, file_path: str | None) -> Image | None:
        if not file_path:
            return None
        candidate = Path(file_path)
        if not candidate.exists():
            return None
        try:
            return Image(str(candidate), width=100 * mm, height=70 * mm, kind='proportional')
        except Exception:
            return None

    def generate(self, project: object, defects: list[object], title: str | None = None) -> Path:
        project_name = getattr(project, 'name', 'Projekt')
        safe_title = (title or project_name).strip() or 'BauVision AI Bericht'
        safe_name = ''.join(ch if ch.isalnum() or ch in {'-', '_'} else '_' for ch in safe_title.lower())
        file_name = f'{safe_name}-{datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")}-{uuid4().hex[:8]}.pdf'
        output_path = self.report_dir / file_name

        styles = getSampleStyleSheet()
        branded_style = ParagraphStyle(
            'BrandLabel',
            parent=styles['BodyText'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            alignment=2,
            textColor=colors.HexColor('#1F2937'),
            spaceAfter=6,
        )
        cover_title_style = ParagraphStyle(
            'CoverTitle',
            parent=styles['Title'],
            fontName='Helvetica-Bold',
            fontSize=22,
            leading=28,
            alignment=1,
            textColor=colors.HexColor('#1F2937'),
            spaceAfter=10,
        )
        label_style = ParagraphStyle(
            'LabelText',
            parent=styles['BodyText'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            textColor=colors.HexColor('#475569'),
        )
        body_style = ParagraphStyle(
            'BodyStrong',
            parent=styles['BodyText'],
            fontName='Helvetica',
            fontSize=10,
            leading=14,
            textColor=colors.HexColor('#1F2937'),
        )
        note_style = ParagraphStyle(
            'NoteStyle',
            parent=styles['BodyText'],
            fontName='Helvetica-Oblique',
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor('#475569'),
            spaceBefore=8,
        )

        story: list[object] = []
        story.append(Paragraph('BSV LASKE – Bausachverständiger', branded_style))
        story.append(Spacer(1, 10))
        story.append(Paragraph('Baustellenbericht / Inspektionsbericht', cover_title_style))
        story.append(Paragraph(f'<b>{project_name}</b>', styles['Heading2']))
        story.append(Spacer(1, 10))

        project_block = Table(
            [
                ['Projekt', self._string_value(project_name)],
                ['Kunde', self._string_value(getattr(project, 'client_name', ''))],
                ['Adresse', self._format_project_address(project)],
                ['Inspektionsdatum', self._string_value(getattr(project, 'inspection_date', 'Nicht angegeben'))],
                ['Erstellt am', datetime.now(timezone.utc).strftime('%d.%m.%Y %H:%M Uhr')],
            ],
            colWidths=[40 * mm, 115 * mm],
        )
        project_block.setStyle(
            TableStyle(
                [
                    ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
                    ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, colors.HexColor('#F8FAFC')]),
                ]
            )
        )
        story.append(project_block)
        story.append(Spacer(1, 18))
        story.append(Paragraph('Vertraulich • Sachverständiger Report', note_style))
        story.append(PageBreak())

        story.append(Paragraph('Dokumentübersicht', styles['Heading2']))
        story.append(Spacer(1, 8))
        story.append(
            Paragraph(
                f'Projekt: {project_name}  •  Kunde: {self._string_value(getattr(project, "client_name", ""))}  •  Mängel: {len(defects)}',
                body_style,
            )
        )
        story.append(Spacer(1, 12))

        if not defects:
            story.append(Paragraph('Für dieses Projekt liegen aktuell keine bestätigten Mängel vor.', body_style))
        else:
            for index, defect in enumerate(defects, start=1):
                defect_title = self._string_value(getattr(defect, 'title', 'Mangel'))
                defect_category = self._string_value(getattr(defect, 'category', 'Sonstiges'))
                description = self._string_value(getattr(defect, 'description', 'Keine Beschreibung angegeben.'))
                status = self._string_value(getattr(defect, 'status', 'Nicht angegeben'))
                created_at = getattr(defect, 'confirmed_at', None) or getattr(defect, 'created_at', None)
                date_label = created_at.isoformat(timespec='seconds') if hasattr(created_at, 'isoformat') else 'Nicht angegeben'
                visible_features = self._as_list(getattr(defect, 'visible_features', None))
                estimated_dimensions = self._string_value(getattr(defect, 'estimated_dimensions', None))
                defect_card = [
                    Paragraph(f'Mangel {index}: {defect_category} – {defect_title}', styles['Heading2']),
                    Paragraph(f'Priorität: {self._string_value(getattr(defect, "priority_suggestion", "Nicht angegeben"))}', label_style),
                    Paragraph(f'Status: {status}', label_style),
                    Paragraph(f'Datum: {date_label}', label_style),
                    Paragraph(f'Beschreibung: {description}', body_style),
                ]

                if visible_features:
                    defect_card.append(Paragraph(f'Sichtbare Merkmale: {"; ".join(visible_features)}', body_style))
                if estimated_dimensions and estimated_dimensions != 'Nicht angegeben':
                    defect_card.append(Paragraph(f'Abmessungen: {estimated_dimensions}', body_style))

                image_flowable = self._image_for_report(getattr(getattr(defect, 'image', None), 'file_path', None))
                if image_flowable is not None:
                    defect_card.append(Spacer(1, 8))
                    defect_card.append(image_flowable)

                defect_card.append(Spacer(1, 8))
                defect_card.append(Paragraph('KI-unterstützt, geprüft durch Sachverständigen', note_style))
                defect_card.append(Spacer(1, 10))
                story.append(KeepTogether(defect_card))

        story.append(Spacer(1, 12))
        story.append(
            Paragraph(
                'Hinweis: Dieser Bericht basiert auf den im Inspektionsprozess gemeldeten und überprüften Mängeln. Die Angaben dienen der Dokumentation und Nachverfolgung der Baustelle.',
                styles['BodyText'],
            )
        )

        def page_setup(canvas, doc):
            canvas.saveState()
            canvas.setTitle('BauVision AI Bericht')
            canvas.setFillColor(colors.HexColor('#334155'))
            canvas.setFont('Helvetica-Bold', 7)
            page_number = canvas.getPageNumber()
            canvas.drawString(25 * mm, 10 * mm, f'Seite {page_number} von {page_number} – BSV LASKE – Vertraulich')
            canvas.restoreState()

        document = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            leftMargin=25,
            rightMargin=25,
            topMargin=30,
            bottomMargin=20,
        )
        document.build(story, onFirstPage=page_setup, onLaterPages=page_setup)
        return output_path
