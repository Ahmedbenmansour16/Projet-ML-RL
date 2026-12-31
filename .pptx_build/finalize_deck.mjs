import path from "node:path";
import { pathToFileURL } from "node:url";
import fs from "node:fs/promises";
const skillDir = "/Users/macbookair/.codex/plugins/cache/openai-primary-runtime/presentations/26.1221.11919/skills/presentations";
const { finalizePresentation } = await import(pathToFileURL(path.join(skillDir, "container_tools/artifact_tool_utils.mjs")).href);
const workspaceDir = "/Users/macbookair/Documents/Rl Ml";
const candidatePath = path.join(workspaceDir, ".pptx_build", "MountainCar_Soutenance_Amelioree_draft.pptx");
const finalPath = path.join(workspaceDir, "presentation_output", "MountainCar_Soutenance_Amelioree.pptx");
await fs.mkdir(path.dirname(finalPath), {recursive:true});
const result = await finalizePresentation({
  workspaceDir,
  candidatePath,
  finalPath,
  pythonExecutable: "/Users/macbookair/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3",
  integrityValidatorPath: path.join(skillDir, "container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skillDir, "container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-bullet-geometry", "--cover-role", "cover"],
  requestedContentSlideCount: 14,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  fontPolicy: {basis:"design", families:["Arial"]},
  verifyArtifactToolImport: true,
  receiptPath: path.join(workspaceDir, ".pptx_build", "MountainCar_Soutenance_Amelioree.validation.json"),
});
console.log(JSON.stringify(result, null, 2));

