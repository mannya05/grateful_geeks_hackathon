from sqlalchemy import Column, Integer, String, Date, Text, DECIMAL, ForeignKey, DateTime, CheckConstraint, func, JSON
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.dialects.postgresql import JSONB
from datetime import date

Base = declarative_base()

class Doctor(Base):
    __tablename__ = "doctors"

    doctor_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    first_name = Column(String(50), nullable=False)
    last_name = Column(String(50), nullable=False)
    dob = Column(Date)
    gender = Column(String(10), nullable=False)
    phone_num = Column(String(20), unique=True)
    email = Column(String(100), unique=True)
    hash_password = Column(Text, nullable = False)
    department = Column(String(100), nullable=False)
    qualification = Column(String(255), nullable=False)
    consultation_fee = Column(DECIMAL(10, 2), nullable=False)
    availability_status = Column(String(30), default="Available")

    __table_args__ = (
        CheckConstraint("gender IN ('M','F','Other')", name="check_doctor_gender"),
        CheckConstraint("availability_status IN ('Available','On leave','Unavailable')", name="check_availability"),
    )

    patients = relationship("Patient", back_populates="doctor")
    appointments = relationship("Appointment", back_populates="doctor")


class Patient(Base):
    __tablename__ = "patients"

    patient_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    dob = Column(Date, nullable=False)
    gender = Column(String(10), nullable=False)
    phone_num = Column(String(20), unique=True)
    email = Column(String(100), unique=True)
    hash_password = Column(Text, nullable = False)
    address = Column(String(255), nullable=False)
    blood_group = Column(String(5))
    allergies = Column(Text)
    prim_doctor_id = Column(Integer, ForeignKey("doctors.doctor_id"))
    my_routine = Column(JSONB, default=[])

    __table_args__ = (
        CheckConstraint("gender IN ('M','F','Other')", name="check_patient_gender"),
    )

    doctor = relationship("Doctor", back_populates="patients")
    appointments = relationship("Appointment", back_populates="patient")
    nurse_maps = relationship("NursePatientMap", back_populates="patient")


class Nurse(Base):
    __tablename__ = "nurses"

    nurse_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    phone_num = Column(String(20), unique=True)
    email = Column(String(100), unique=True)
    department = Column(String(100), nullable=False)
    qualification = Column(String(255), nullable=False)
    shift = Column(String(20), nullable=False)

    __table_args__ = (
        CheckConstraint("shift IN ('Day','Night','Rotational')", name="check_shift"),
    )

    nurse_maps = relationship("NursePatientMap", back_populates="nurse")


class Appointment(Base):
    __tablename__ = "appointments"

    appointment_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    patient_id = Column(Integer, ForeignKey("patients.patient_id", ondelete="CASCADE"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("doctors.doctor_id", ondelete="CASCADE"), nullable=False)
    appointment_date = Column(DateTime, nullable=False)
    status = Column(String(20), default="Scheduled")
    notes = Column(Text)
    reason = Column(Text)

    __table_args__ = (
        CheckConstraint("status IN ('Scheduled','Completed','Cancelled')", name="check_status"),
    )

    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")


class NursePatientMap(Base):
    __tablename__ = "nurse_patient_map"

    map_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nurse_id = Column(Integer, ForeignKey("nurses.nurse_id", ondelete="CASCADE"), nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.patient_id", ondelete="CASCADE"), nullable=False)
    shift = Column(String(20), nullable=False)
    start_date = Column(Date, nullable=False, default=date.today)
    end_date = Column(Date)

    __table_args__ = (
        CheckConstraint("shift IN ('Day','Night','Rotational')", name="check_map_shift"),
    )

    nurse = relationship("Nurse", back_populates="nurse_maps")
    patient = relationship("Patient", back_populates="nurse_maps")
