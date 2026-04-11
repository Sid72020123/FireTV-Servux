# Run the main script:
import os
import subprocess


def is_running_in_termux():
    if "PREFIX" in os.environ and "/com.termux/" in os.environ["PREFIX"]:
        return True

    if "TERMUX_VERSION" in os.environ:
        return True

    return False


def check_and_create_termux_session(session_name: str):
    try:
        check_process = subprocess.run(
            ["tmux", "has-session", "-t", session_name],
            capture_output=True,
            check=False,
        )

        if check_process.returncode == 0:
            return True

        subprocess.run(["tmux", "new-session", "-d", "-s", session_name], check=True)

    except FileNotFoundError:
        print("Error: 'tmux' command not found.")
    except subprocess.CalledProcessError as e:
        print(f"An error occurred while managing tmux sessions: {e}")


if __name__ == "__main__":
    if is_running_in_termux():
        try:
            session_name = "FTV"
            print(
                "[*] Termux: Termux Environment detected!\n[*] Termux: Performing necessary setup..."
            )
            subprocess.run(["sshd"], check=False)  # Sometimes required...
            subprocess.run(
                ["termux-wake-lock"], check=False
            )  # Auto perform the "Aquire Wakelock" action to keep this program alive for a long time
            os.system(
                """termux-notification --id "100" --title "FireTV Servux" --content "Running..." --priority "high" --ongoing"""
            )  # Send a high-priority location to prevent Android from stopping this program after a long time...

            check_and_create_termux_session(session_name)
            subprocess.run(
                ["tmux", "send-keys", "-t", session_name, "python main.py", "C-m"],
                check=True,
            )
            subprocess.run(
                ["tmux", "attach", "-t", "FTV"], check=False
            )  # Attach the session to see the output...

            # subprocess.run(["tmux attach -t FTV"], check=False)
            # subprocess.run(["cd ftvs"])
            # subprocess.run(["python main.py"])
        except Exception as E:
            print(f"[*] Termux Exception: {E}")
            os.system("python3 main.py")
    else:
        os.system("python3 main.py")
