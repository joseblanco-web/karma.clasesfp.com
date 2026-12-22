/** Describe las rutas, operaciones y campos que utilizan los formularios de gestión académica. */
export type AcademicEntityKey = 'groups' | 'students' | 'enrollments' | 'assignments'
export type AcademicField = {
  name: string
  label: string
  kind: 'text' | 'number' | 'boolean' | 'select'
  required: boolean
  options?: string[]
  minLength?: number
  maxLength?: number
  minimum?: number
  maximum?: number
  hint?: string
  pattern?: string
  nullable?: boolean
}
export type AcademicAction = {
  method: 'POST' | 'PATCH' | 'PUT'
  path: string
  fields: AcademicField[]
  required: string[]
}
export type AcademicEntity = {
  name: string
  listPath: string | null
  create?: AcademicAction
  edit?: AcademicAction
  canSetActive?: boolean
}
export const academicEntities: Record<AcademicEntityKey, AcademicEntity> = {
  "groups": {
    "name": "Grupos",
    "listPath": "/api/admin/groups",
    "create": {
      "method": "POST",
      "path": "/api/admin/groups",
      "fields": [
        {
          "name": "name",
          "label": "Nombre del grupo",
          "kind": "text",
          "required": true,
          "minLength": 1,
          "maxLength": 100
        },
        {
          "name": "academic_year",
          "label": "Curso académico",
          "kind": "text",
          "required": true,
          "pattern": "^[0-9]{4}-[0-9]{4}$",
          "hint": "Formato AAAA-AAAA, con años consecutivos. Ejemplo: 2026-2027."
        }
      ],
      "required": [
        "name",
        "academic_year"
      ]
    },
    "edit": {
      "method": "PATCH",
      "path": "/api/admin/groups/{group_id}",
      "fields": [
        { "name": "name", "label": "Nombre del grupo", "kind": "text", "required": true, "minLength": 1, "maxLength": 100 }
      ],
      "required": ["name"]
    },
    "canSetActive": true
  },
  "students": {
    "name": "Alumnado",
    "listPath": "/api/admin/students",
    "create": {
      "method": "POST",
      "path": "/api/admin/students",
      "fields": [
        {
          "name": "first_name",
          "label": "Nombre",
          "kind": "text",
          "required": true,
          "minLength": 1,
          "maxLength": 100
        },
        {
          "name": "last_name",
          "label": "Apellidos",
          "kind": "text",
          "required": true,
          "minLength": 1,
          "maxLength": 150
        },
        {
          "name": "nia",
          "label": "NIA",
          "kind": "text",
          "required": false,
          "minLength": 1,
          "maxLength": 30,
          "hint": "Opcional. Hasta 30 caracteres.",
          "nullable": true
        },
        {
          "name": "user_id",
          "label": "Cuenta asociada",
          "kind": "number",
          "required": false,
          "nullable": true
        }
      ],
      "required": [
        "first_name",
        "last_name"
      ]
    },
    "edit": {
      "method": "PATCH", "path": "/api/admin/students/{student_id}",
      "fields": [
        { "name": "first_name", "label": "Nombre", "kind": "text", "required": true, "maxLength": 100 },
        { "name": "last_name", "label": "Apellidos", "kind": "text", "required": true, "maxLength": 150 },
        { "name": "nia", "label": "NIA", "kind": "text", "required": false, "nullable": true, "maxLength": 30, "hint": "Opcional. Hasta 30 caracteres." }
      ], "required": []
    },
    "canSetActive": false
  },
  "enrollments": {
    "name": "Matrículas",
    "listPath": "/api/admin/enrollments",
    "create": {
      "method": "POST",
      "path": "/api/admin/enrollments",
      "fields": [
        {
          "name": "student_id",
          "label": "Alumno/a",
          "kind": "number",
          "required": true
        },
        {
          "name": "group_id",
          "label": "Grupo",
          "kind": "number",
          "required": true
        },
      ],
      "required": [
        "student_id",
        "group_id"
      ]
    },
    "edit": {
      "method": "PATCH", "path": "/api/admin/enrollments/{enrollment_id}",
      "fields": [{ "name": "alias", "label": "Alias", "kind": "text", "required": true,
        "minLength": 3, "maxLength": 20, "pattern": "^[A-Za-z0-9]{3,20}$" }],
      "required": []
    },
    "canSetActive": true
  },
  "assignments": {
    "name": "Asignaciones docentes",
    "listPath": "/api/admin/teaching-assignments",
    "create": {
      "method": "POST",
      "path": "/api/admin/teaching-assignments",
      "fields": [
        {
          "name": "teacher_user_id",
          "label": "Profesor/a",
          "kind": "number",
          "required": true
        },
        {
          "name": "group_id",
          "label": "Grupo",
          "kind": "number",
          "required": true
        }
      ],
      "required": [
        "teacher_user_id",
        "group_id"
      ]
    },
    "canSetActive": true
  }
}
