from pathlib import Path

message = "Hello from LinuxBox"
print(message)
Path("greeting.txt").write_text(message + "\n", encoding="utf-8")
