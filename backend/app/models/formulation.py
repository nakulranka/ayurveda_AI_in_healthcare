import uuid
from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, Float, ForeignKey, Boolean, Integer
from sqlalchemy.orm import relationship
from backend.app.database import Base


def gen_uuid():
    return str(uuid.uuid4())


class Formulation(Base):
    __tablename__ = "formulations"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    plant_id = Column(String(36), ForeignKey("medicinal_plants.id"), nullable=False, index=True)
    name = Column(String(300))
    formulation_type = Column(String(100))              # decoction/powder/paste/oil/etc
    administration_route = Column(String(100))
    source_record_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    plant = relationship("MedicinalPlant", back_populates="formulations")
    ingredients = relationship("FormulationIngredient", back_populates="formulation", cascade="all, delete-orphan")
    preparation_steps = relationship("PreparationStep", back_populates="formulation", cascade="all, delete-orphan")


class FormulationIngredient(Base):
    __tablename__ = "formulation_ingredients"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    formulation_id = Column(String(36), ForeignKey("formulations.id"), nullable=False, index=True)
    ingredient_name = Column(String(300), nullable=False)
    botanical_name = Column(String(300))
    plant_part = Column(String(100))
    quantity_value = Column(String(50))                 # nullable if not documented
    quantity_unit = Column(String(50))                  # nullable if not documented
    quantity_source_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)
    quantity_has_conflict = Column(Boolean, default=False)
    quantity_conflict_sources_json = Column(Text, default="[]")
    is_primary_ingredient = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    formulation = relationship("Formulation", back_populates="ingredients")


class PreparationStep(Base):
    __tablename__ = "preparation_steps"

    id = Column(String(36), primary_key=True, default=gen_uuid)
    formulation_id = Column(String(36), ForeignKey("formulations.id"), nullable=False, index=True)
    step_number = Column(Integer, nullable=False)
    instruction = Column(Text, nullable=False)
    source_record_id = Column(String(36), ForeignKey("source_records.id"), nullable=True)

    formulation = relationship("Formulation", back_populates="preparation_steps")
