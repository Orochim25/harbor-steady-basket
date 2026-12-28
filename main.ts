// Harbor Steady Basket sandbox entrypoint.
// The grader runs this offline; it only stages the bind receipt file.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const dest = process.env.MAKEFUN_OUTPUT_DIR || "/output";
mkdirSync(dest, { recursive: true });
copyFileSync(join(here, "PREDICTED.json"), join(dest, "PREDICTED.json"));
console.log("harbor-steady-basket: PREDICTED.json staged in", dest);
