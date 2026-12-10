/** Catálogo local de animales sugeridos para el alias de matrícula. La API comprueba la unicidad del alias. */
export type AcademicAnimal = { code: string; label: string }

export const ACADEMIC_ANIMALS: readonly AcademicAnimal[] = [
  { code: 'AGUILAREIAL', label: 'Águila real' },
  { code: 'LLOPIBERIC', label: 'Lobo ibérico' },
  { code: 'GUINEUARTICA', label: 'Zorro ártico' },
  { code: 'LLEOVALENT', label: 'León valiente' },
  { code: 'TIGREBENGALA', label: 'Tigre de Bengala' },
  { code: 'PANTERANEGRA', label: 'Pantera Negra' },
  { code: 'OSBRU', label: 'Oso pardo' },
  { code: 'DOFIMULAR', label: 'Delfín mular' },
  { code: 'TAUROBLAU', label: 'Tiburón azul' },
  { code: 'FALCOPELEGRI', label: 'Halcón peregrino' },
  { code: 'FLAMENCROSA', label: 'Flamenco rosa' },
  { code: 'CAMALEOVERD', label: 'Camaleón verde' },
  { code: 'CAVALLALAT', label: 'Caballo alado' },
  { code: 'CANGURROIG', label: 'Canguro rojo' },
  { code: 'ERICOBLAU', label: 'Erizo azul' },
  { code: 'PANDAGEGANT', label: 'Panda gigante' },
  { code: 'COALADAURAT', label: 'Koala dorado' },
  { code: 'TEIXOCORATJOS', label: 'Tejón valiente' },
] as const

/** Comprueba que el código tenga entre 3 y 20 caracteres alfanuméricos ASCII. */
export function validAliasCode(code: string): boolean {
  return /^[A-Za-z0-9]{3,20}$/.test(code)
}

/** Busca el animal por código sin distinguir mayúsculas de minúsculas. */
export function animalByCode(code: string): AcademicAnimal | undefined {
  return ACADEMIC_ANIMALS.find((animal) => animal.code === code.toUpperCase())
}

/** Devuelve el nombre con su código o el código recibido si no figura en el catálogo. */
export function animalLabel(code: string): string {
  const animal = animalByCode(code)
  return animal ? `${animal.label} (${animal.code})` : code
}
