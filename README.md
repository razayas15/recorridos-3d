# Recorridos 3D (prototipo)

Prototipo personal y privado para mostrar propiedades en 3D dentro de la web de una inmobiliaria.
Primer caso de referencia: una inmobiliaria de Pinamar (cliente beta, a confirmar).
Si funciona, se evalúa pasarlo a studio74dev.

## Estado
- Etapa: prototipo web armado (home + ficha 3D). Falta el escaneo real y las medidas con cinta.
- Repositorio público: no subir datos personales, fotos de clientes ni direcciones (Ley 25.326).

## Documentos
- [Herramientas](docs/herramientas.md): qué usamos para capturar, editar y mostrar.
- [Plan del prototipo](docs/plan-prototipo.md): qué se construye, en qué orden y cómo se mide.
- [Guía de captura](docs/guia-captura.md): cómo grabar el depto con el celular.
- [Prototipo web](docs/prototipo-web.md): cómo verlo, cómo está armado y qué falta.

## Estructura prevista
- `docs/`: decisiones y relevamiento técnico.
- `web/`: maqueta de la web (home + ficha con visor 3D), HTML estático. Ver con `python -m http.server` dentro de `web/`.
- `capturas/`: archivos 3D livianos de prueba (los pesados van fuera de git).
