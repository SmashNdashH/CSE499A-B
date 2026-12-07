// Kept apart from HeroScene3D.tsx so the home page can ask this without loading the 3D library.
export function webglAvailable(): boolean {
  try {
    const c = document.createElement('canvas');
    return !!(c.getContext('webgl2') ?? c.getContext('webgl'));
  } catch {
    return false;
  }
}
