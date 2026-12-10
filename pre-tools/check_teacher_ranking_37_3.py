#!/usr/bin/env python3
"""Consulta en SQLite el curso, el modo de clasificación y las asignaciones del docente indicado con --teacher-id."""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'backend'))

from sqlalchemy import select
from app.db.session import SessionLocal
from app.models import Group, SystemSettings, TeachingAssignment, User


def main():
    parser = argparse.ArgumentParser(description='Diagnòstic segur del rànquing docent')
    parser.add_argument('--teacher-id', type=int, required=True, help='ID del compte TEACHER, visible en Administració → Usuaris')
    args = parser.parse_args()
    with SessionLocal() as db:
        setting = db.get(SystemSettings, 1)
        print('Curs acadèmic configurat:', setting.current_academic_year if setting else 'NO CONFIGURAT')
        print('Mode de rànquing:', setting.ranking_mode if setting else 'NO CONFIGURAT')
        teacher = db.get(User, args.teacher_id)
        if teacher is None:
            print('ERROR: el compte no existix.')
            return
        if teacher.role != 'TEACHER':
            print('ERROR: el compte no té rol TEACHER.')
            return
        if not teacher.is_active:
            print('ERROR: el compte docent està desactivat.')
        assignments = db.execute(select(TeachingAssignment, Group)
            .join(Group, TeachingAssignment.group_id == Group.id)
            .where(TeachingAssignment.teacher_user_id == teacher.id)
            .order_by(Group.name)).all()
        print('Assignacions docents totals:', len(assignments))
        valid = 0
        for assignment, group in assignments:
            current = bool(setting and group.academic_year == setting.current_academic_year)
            allowed = assignment.is_active and current
            valid += int(allowed)
            print(f'  Grup #{group.id} — {group.name} ({group.academic_year}): '
                  f'assignació {"activa" if assignment.is_active else "inactiva"}; '
                  f'curs {"vigent" if current else "no vigent"}; '
                  f'{"VISIBLE" if allowed else "NO VISIBLE"}')
        print('Grups visibles potencials:', valid)
        if setting and setting.ranking_mode == 'DISABLED':
            print('ATENCIÓ: el rànquing està desactivat globalment i FastAPI respondrà HTTP 403.')
        elif not valid:
            print('ATENCIÓ: activa una assignació i comprova el curs acadèmic del grup.')


if __name__ == '__main__':
    main()
