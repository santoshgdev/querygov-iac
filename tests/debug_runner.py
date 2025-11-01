import os
import sys
from pulumi.automation import LocalWorkspace, UpResult, ProjectSettings, Stack

# --- Configuration ---
PULUMI_PROJECT_NAME = "querygov-iac"
PULUMI_STACK_NAME = "dev"


# ---------------------

def main():
    """
    Uses the Pulumi Automation API to run a 'pulumi up' operation and
    stream the output to the console. This allows the PyCharm debugger
    to attach to the Pulumi program.
    """
    print("Starting Pulumi Automation API runner...")

    try:
        # Ensure the pulumi executable is in the PATH for subprocess calls
        pulumi_bin_dir = "/home/linuxbrew/.linuxbrew/bin"
        if pulumi_bin_dir not in os.environ.get("PATH", ""):
            os.environ["PATH"] = f"{pulumi_bin_dir}:{os.environ.get('PATH', '')}"

        # Ensure the virtual environment's site-packages is in PYTHONPATH for the Pulumi program
        venv_site_packages = os.path.join(os.path.dirname(os.path.dirname(sys.executable)), "lib", f"python{sys.version_info.major}.{sys.version_info.minor}", "site-packages")
        if venv_site_packages not in os.environ.get("PYTHONPATH", ""):
            os.environ["PYTHONPATH"] = f"{venv_site_packages}:{os.environ.get('PYTHONPATH', '')}"

        # Set the AWS profile from an environment variable
        aws_profile = os.environ.get("AWS_PROFILE")
        if not aws_profile:
            raise ValueError("AWS_PROFILE environment variable must be set")

        print(f"Using AWS Profile: {aws_profile}")

        # Create a workspace and select the stack
        workspace = LocalWorkspace(
            work_dir=os.getcwd(),
            project_settings=ProjectSettings(name=PULUMI_PROJECT_NAME, runtime="python")
        )
        stack = Stack.select(PULUMI_STACK_NAME, workspace)

        print(f"Successfully selected stack '{stack.name}'")

        # Run the 'up' operation
        up_result: UpResult = stack.up(on_output=print, attach_debugger=True)

        # Print the outputs
        print("\n--- Outputs ---")
        for key, value in up_result.outputs.items():
            print(f"{key}: {value.value}")

    except Exception as e:
        print(f"\nAn error occurred: {e}")
        # You might want to add more specific error handling here


if __name__ == "__main__":
    main()