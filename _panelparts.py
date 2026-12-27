"""Split panel_texts cost between the command scan and container listing."""
import time
import spectator

raw = spectator.console_text()
start = time.perf_counter()
lines = raw.splitlines()
print(f"splitlines {time.perf_counter() - start:.3f}s lines {len(lines)}")
start = time.perf_counter()
spectator.container_listing(lines)
print(f"container_listing {time.perf_counter() - start:.3f}s")
start = time.perf_counter()
spectator.panel_texts(raw)
print(f"panel_texts {time.perf_counter() - start:.3f}s")
start = time.perf_counter()
spectator.render_map(raw)
print(f"render_map {time.perf_counter() - start:.3f}s")
start = time.perf_counter()
spectator.render_log_text(raw)
print(f"render_log_text {time.perf_counter() - start:.3f}s")
