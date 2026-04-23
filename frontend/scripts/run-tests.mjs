import { execFileSync } from "node:child_process";
import { mkdirSync, mkdtempSync, readdirSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";

const frontendRoot = path.resolve(fileURLToPath(new URL("..", import.meta.url)));
const nodeModulesBin = path.join(frontendRoot, "node_modules", ".bin");
const tscBin = path.join(nodeModulesBin, process.platform === "win32" ? "tsc.cmd" : "tsc");

function walk(dir) {
  const entries = [];
  const items = readDirSafe(dir);
  for (const item of items) {
    const fullPath = path.join(dir, item.name);
    if (item.isDirectory()) {
      entries.push(...walk(fullPath));
    } else if (item.isFile() && /\.(test)\.tsx?$/.test(item.name)) {
      entries.push(fullPath);
    }
  }
  return entries;
}

function readDirSafe(dir) {
  try {
    return readdirSync(dir, { withFileTypes: true });
  } catch {
    return [];
  }
}

function patchCompiledImportExtensions(dir) {
  for (const item of readDirSafe(dir)) {
    const fullPath = path.join(dir, item.name);
    if (item.isDirectory()) {
      patchCompiledImportExtensions(fullPath);
      continue;
    }
    if (!item.isFile() || !fullPath.endsWith(".js")) continue;
    let content = readFileSync(fullPath, "utf8");
    const rewrite = (pattern) =>
      content.replace(pattern, (match, prefix, specifier, suffix) => {
        if (specifier.endsWith(".js") || specifier.endsWith(".mjs") || specifier.endsWith(".cjs") || specifier.endsWith(".json")) {
          return match;
        }
        return `${prefix}${specifier}.js${suffix}`;
      });
    content = rewrite(/(from\s+["'])(\.{1,2}\/[^"']+?)(["'])/g);
    content = rewrite(/(import\(\s*["'])(\.{1,2}\/[^"']+?)(["']\s*\))/g);
    writeFileSync(fullPath, content);
  }
}

const testFiles = walk(path.join(frontendRoot, "src"));
if (testFiles.length === 0) {
  console.log("No frontend tests found.");
  process.exit(0);
}

const tempRoot = mkdtempSync(path.join(tmpdir(), "frontend-test-runner-"));
const tempDistRoot = path.join(tempRoot, "dist");
const tsconfigPath = path.join(tempRoot, "tsconfig.test.json");
const packageJsonPath = path.join(tempDistRoot, "package.json");

mkdirSync(tempDistRoot, { recursive: true });
try {
  symlinkSync(path.join(frontendRoot, "node_modules"), path.join(tempRoot, "node_modules"), "dir");
} catch {
  // If the symlink already exists or the platform does not support it, continue.
}
writeFileSync(
  tsconfigPath,
  JSON.stringify(
    {
      compilerOptions: {
        target: "ES2022",
        module: "ES2022",
        moduleResolution: "Bundler",
        lib: ["ES2022", "DOM", "DOM.Iterable"],
        strict: true,
        esModuleInterop: true,
        allowSyntheticDefaultImports: true,
        skipLibCheck: true,
        rootDir: frontendRoot,
        outDir: tempDistRoot,
        sourceMap: false,
        noEmitOnError: true,
        resolveJsonModule: true,
      },
      files: [path.join(frontendRoot, "src", "vite-env.d.ts"), ...testFiles],
    },
    null,
    2,
  ),
);

writeFileSync(packageJsonPath, JSON.stringify({ type: "module" }, null, 2));

try {
  execFileSync(tscBin, ["-p", tsconfigPath], { cwd: frontendRoot, stdio: "inherit" });
  patchCompiledImportExtensions(tempDistRoot);
  for (const file of testFiles) {
    const relative = path.relative(frontendRoot, file).replace(/\.tsx?$/, ".js");
    const compiled = path.join(tempDistRoot, relative);
    execFileSync(process.execPath, [compiled], {
      cwd: frontendRoot,
      stdio: "inherit",
    });
  }
  console.log(`Executed ${testFiles.length} frontend test file(s).`);
} finally {
  rmSync(tempRoot, { recursive: true, force: true });
}
