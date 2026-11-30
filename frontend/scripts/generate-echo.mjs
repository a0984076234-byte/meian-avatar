import { writeFile } from "node:fs/promises";
import * as THREE from "three";
import { GLTFExporter } from "three/addons/exporters/GLTFExporter.js";

globalThis.FileReader = class {
  async readAsArrayBuffer(blob) {
    this.result = await blob.arrayBuffer();
    this.onloadend?.();
  }
};

const group = new THREE.Group();
const materials = {
  shell: new THREE.MeshStandardMaterial({ color: 0xb3d8bc, roughness: 0.45 }),
  suit: new THREE.MeshStandardMaterial({ color: 0x244b46, roughness: 0.6 }),
  dark: new THREE.MeshStandardMaterial({ color: 0x182624, roughness: 0.65 }),
  light: new THREE.MeshStandardMaterial({ color: 0xf0cd80, emissive: 0x5c3f17 }),
};

function part(geometry, material, position, scale, morphName, morphScale) {
  if (morphName) {
    const shape = geometry.attributes.position.clone();
    for (let i = 0; i < shape.count; i++) shape.setY(i, shape.getY(i) * morphScale);
    shape.name = morphName;
    geometry.morphAttributes.position = [shape];
  }
  const mesh = new THREE.Mesh(geometry, materials[material]);
  mesh.position.set(...position);
  mesh.scale.set(...scale);
  group.add(mesh);
}

part(new THREE.CapsuleGeometry(0.45, 0.45, 8, 24), "suit", [0, -0.75, 0], [1.32, 1, 0.72]);
part(new THREE.SphereGeometry(0.62, 32, 24), "shell", [0, 0.27, 0], [1.15, 1, 0.84]);
part(new THREE.SphereGeometry(0.5, 32, 24), "dark", [0, 0.27, 0.32], [1.18, 0.64, 0.53]);
for (const side of [-1, 1]) {
  part(new THREE.SphereGeometry(0.085, 16, 12), "light", [side * 0.23, 0.34, 0.553], [1, 1, 0.36], "eye", 0.08);
}
part(new THREE.SphereGeometry(0.12, 16, 12), "light", [0, 0.13, 0.565], [1, 0.21, 0.31], "mouth", 4);
part(new THREE.CylinderGeometry(0.025, 0.035, 0.24), "suit", [0.27, 0.9, 0], [1, 1, 1]);
part(new THREE.SphereGeometry(0.06, 16, 12), "light", [0.27, 1.03, 0], [1, 1, 1]);

const asset = await new GLTFExporter().parseAsync(group, { binary: true });
await writeFile(new URL("../public/assets/models/echo.glb", import.meta.url), new Uint8Array(asset));
