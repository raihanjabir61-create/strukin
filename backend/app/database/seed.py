"""Seed kategori bawaan sistem StrukIn."""

from sqlalchemy.orm import Session
from app.models.entities import Category

DEFAULT_CATEGORIES = [
    ("Makanan dan Minuman", "Belanja makanan, minuman, kafe, dan restoran"),
    ("Kebutuhan Rumah Tangga", "Sabun, deterjen, perlengkapan rumah"),
    ("Kesehatan", "Obat-obatan, vitamin, klinik"),
    ("Transportasi", "BBM, parkir, tol, transportasi umum"),
    ("Perawatan Pribadi", "Skincare, perlengkapan mandi, potong rambut"),
    ("Hiburan", "Bioskop, langganan streaming, rekreasi"),
    ("Lainnya", "Pengeluaran lain yang belum masuk kategori khusus"),
]


def seed_default_categories(db: Session) -> None:
    """Menambahkan kategori global jika belum tersedia di database."""
    existing = {
        cat.name
        for cat in db.query(Category).filter(Category.user_id.is_(None)).all()
    }
    created = False
    for name, desc in DEFAULT_CATEGORIES:
        if name not in existing:
            db.add(Category(user_id=None, name=name, description=desc))
            created = True
    if created:
        db.commit()
