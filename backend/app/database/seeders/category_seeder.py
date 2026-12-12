from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models.category import Category


DEFAULT_CATEGORIES = [
    {
        "name": "Seminar",
        "slug": "seminar",
        "description": (
            "Kegiatan seminar, webinar, kuliah umum, "
            "dan diskusi ilmiah."
        ),
        "icon": "Presentation",
        "color": "#2563EB",
    },
    {
        "name": "Workshop",
        "slug": "workshop",
        "description": (
            "Kegiatan pembelajaran praktis untuk "
            "mengembangkan keterampilan mahasiswa."
        ),
        "icon": "Wrench",
        "color": "#7C3AED",
    },
    {
        "name": "Pelatihan",
        "slug": "pelatihan",
        "description": (
            "Program pelatihan soft skill, hard skill, "
            "dan pengembangan kompetensi."
        ),
        "icon": "BookOpen",
        "color": "#0891B2",
    },
    {
        "name": "Kompetisi",
        "slug": "kompetisi",
        "description": (
            "Perlombaan dan kompetisi akademik maupun "
            "nonakademik."
        ),
        "icon": "Trophy",
        "color": "#D97706",
    },
    {
        "name": "Akademik",
        "slug": "akademik",
        "description": (
            "Kegiatan pendidikan, penelitian, "
            "dan pengembangan akademik mahasiswa."
        ),
        "icon": "GraduationCap",
        "color": "#4F46E5",
    },
    {
        "name": "Organisasi",
        "slug": "organisasi",
        "description": (
            "Kegiatan organisasi mahasiswa, kepemimpinan, "
            "dan pengembangan kelembagaan."
        ),
        "icon": "Users",
        "color": "#0D9488",
    },
    {
        "name": "Olahraga",
        "slug": "olahraga",
        "description": (
            "Kegiatan olahraga, kebugaran, "
            "dan pertandingan antarmahasiswa."
        ),
        "icon": "Dumbbell",
        "color": "#16A34A",
    },
    {
        "name": "Seni dan Budaya",
        "slug": "seni-dan-budaya",
        "description": (
            "Kegiatan kesenian, pertunjukan, "
            "kreativitas, dan pelestarian budaya."
        ),
        "icon": "Palette",
        "color": "#DB2777",
    },
    {
        "name": "Sosial dan Pengabdian",
        "slug": "sosial-dan-pengabdian",
        "description": (
            "Kegiatan relawan, bakti sosial, "
            "dan pengabdian kepada masyarakat."
        ),
        "icon": "HeartHandshake",
        "color": "#EA580C",
    },
    {
        "name": "Karier dan Magang",
        "slug": "karier-dan-magang",
        "description": (
            "Kegiatan persiapan karier, rekrutmen, "
            "magang, dan pengembangan profesional."
        ),
        "icon": "BriefcaseBusiness",
        "color": "#475569",
    },
    {
        "name": "Kewirausahaan",
        "slug": "kewirausahaan",
        "description": (
            "Kegiatan bisnis, startup, inovasi, "
            "dan pengembangan jiwa kewirausahaan."
        ),
        "icon": "Lightbulb",
        "color": "#CA8A04",
    },
    {
        "name": "Keagamaan",
        "slug": "keagamaan",
        "description": (
            "Kegiatan keagamaan, kerohanian, "
            "dan pengembangan nilai spiritual."
        ),
        "icon": "Heart",
        "color": "#059669",
    },
]


def seed_categories(db: Session) -> dict[str, int]:
    created = 0
    skipped = 0

    for category_data in DEFAULT_CATEGORIES:
        statement = select(Category).where(
            or_(
                Category.slug == category_data["slug"],
                Category.name == category_data["name"],
            )
        )

        existing_category = db.scalars(statement).first()

        if existing_category is not None:
            skipped += 1

            print(
                f"[SKIPPED] {category_data['name']} "
                "already exists"
            )

            continue

        category = Category(
            **category_data,
            is_active=True,
        )

        db.add(category)

        created += 1

        print(f"[PENDING] {category_data['name']}")

    db.flush()

    return {
        "created": created,
        "skipped": skipped,
        "total": len(DEFAULT_CATEGORIES),
    }