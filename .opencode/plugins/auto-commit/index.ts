import { execFile } from "node:child_process"

// Auto commit + push after the agent finishes a turn (`session.idle`).
// Project-local: only repos that contain this directory are touched.
// shortcut: commits every idle turn, add a manual-approval flow if that is too noisy.

const DEBOUNCE_MS = 20_000
const TIMEOUT_MS = 60_000

const timers = new Map<string, ReturnType<typeof setTimeout>>()
const chains = new Map<string, Promise<void>>()

function git(cwd: string, args: string[]): Promise<{ stdout: string; stderr: string }> {
  return new Promise((resolve, reject) => {
    execFile("git", args, { cwd, timeout: TIMEOUT_MS, windowsHide: true }, (error, stdout, stderr) => {
      if (error) reject(Object.assign(error, { stdout, stderr }))
      else resolve({ stdout, stderr })
    })
  })
}

async function autoCommit(directory: string): Promise<void> {
  try {
    const status = await git(directory, ["status", "--porcelain"])
    if (!status.stdout.trim()) return
    const branch = (await git(directory, ["rev-parse", "--abbrev-ref", "HEAD"])).stdout.trim()
    if (!branch || branch === "HEAD") return
    await git(directory, ["add", "-A"])
    await git(directory, ["commit", "-m", `chore: auto-commit ${new Date().toISOString()}`])
    const remotes = (await git(directory, ["remote"])).stdout.split("\n").map((s) => s.trim())
    if (remotes.includes("origin")) await git(directory, ["push", "origin", branch])
  } catch (error) {
    console.error("[auto-commit]", error instanceof Error ? error.message : error)
  }
}

function enqueue(directory: string): void {
  const prev = chains.get(directory) ?? Promise.resolve()
  const next = prev.then(() => autoCommit(directory))
  chains.set(directory, next)
  void next.finally(() => {
    if (chains.get(directory) === next) chains.delete(directory)
  })
}

function schedule(directory: string): void {
  const prev = timers.get(directory)
  if (prev) clearTimeout(prev)
  timers.set(
    directory,
    setTimeout(() => {
      timers.delete(directory)
      enqueue(directory)
    }, DEBOUNCE_MS),
  )
}

export default {
  id: "auto-commit",
  async setup(ctx: any) {
    const fallback: string | undefined = ctx?.location?.directory
    if (!fallback) return
    const controller = new AbortController()
    void (async () => {
      try {
        for await (const event of ctx.event.subscribe({
          types: ["session.idle"],
          signal: controller.signal,
        })) {
          schedule(event?.location?.directory ?? fallback)
        }
      } catch (error) {
        if (!controller.signal.aborted) console.error("[auto-commit] event stream failed", error)
      }
    })()
    return () => {
      controller.abort()
      for (const timer of timers.values()) clearTimeout(timer)
      timers.clear()
    }
  },
}
