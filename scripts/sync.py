#!/usr/bin/env python3
import os
import sys
import argparse
import subprocess

def run_command(cmd, cwd=None, capture_output=True, check=False):
    return subprocess.run(cmd, cwd=cwd, capture_output=capture_output, text=True, check=check)

def get_repo_name(project_dir):
    return os.path.basename(os.path.abspath(project_dir))

def check_auth():
    result = run_command(["gh", "auth", "status"])
    if result.returncode != 0:
        print("Error: GitHub CLI is not authenticated. Run 'gh auth login'.", file=sys.stderr)
        return False
    return True

def is_git_repo(project_dir):
    result = run_command(["git", "rev-parse", "--is-inside-work-tree"], cwd=project_dir)
    return result.returncode == 0 and result.stdout.strip() == "true"

def has_origin_remote(project_dir):
    result = run_command(["git", "remote", "get-url", "origin"], cwd=project_dir)
    return result.returncode == 0

def check_repo_exists(repo_name):
    # Just check if the user has a repo with this name
    result = run_command(["gh", "repo", "view", repo_name])
    return result.returncode == 0

def create_github_repo(project_dir, repo_name):
    print(f"Creating repository {repo_name} on GitHub...")
    result = run_command(
        ["gh", "repo", "create", repo_name, "--public", "--source=.", "--remote=origin"],
        cwd=project_dir
    )
    if result.returncode != 0:
        print(f"Error creating repository: {result.stderr}", file=sys.stderr)
        return False
    return True

def set_remote_origin(project_dir, repo_name):
    # gh repo view <name> --json url -q .url
    result = run_command(["gh", "repo", "view", repo_name, "--json", "url", "-q", ".url"])
    if result.returncode == 0:
        url = result.stdout.strip()
        run_command(["git", "remote", "add", "origin", url], cwd=project_dir)
        return True
    return False

def push_code(project_dir):
    print("Pushing code to GitHub...")
    # Get current branch
    branch_result = run_command(["git", "branch", "--show-current"], cwd=project_dir)
    branch = branch_result.stdout.strip() if branch_result.returncode == 0 and branch_result.stdout.strip() else "master"

    push_result = run_command(["git", "push", "-u", "origin", branch], cwd=project_dir)
    if push_result.returncode != 0:
        if branch == "master":
            push_main = run_command(["git", "push", "-u", "origin", "main"], cwd=project_dir)
            if push_main.returncode != 0:
                print(f"Failed to push to master or main:\n{push_result.stderr}\n{push_main.stderr}", file=sys.stderr)
                return False
        else:
            print(f"Failed to push to {branch}:\n{push_result.stderr}", file=sys.stderr)
            return False

    run_command(["git", "push", "origin", "--tags"], cwd=project_dir)
    return True

def sync_project(project_dir):
    if not os.path.exists(project_dir):
        print(f"Error: Directory {project_dir} does not exist.", file=sys.stderr)
        sys.exit(1)

    if not is_git_repo(project_dir):
        print(f"Error: {project_dir} is not a valid Git repository.", file=sys.stderr)
        sys.exit(1)

    if not check_auth():
        sys.exit(1)

    repo_name = get_repo_name(project_dir)

    if not has_origin_remote(project_dir):
        if check_repo_exists(repo_name):
            if not set_remote_origin(project_dir, repo_name):
                sys.exit(1)
        else:
            if not create_github_repo(project_dir, repo_name):
                sys.exit(1)
            print("Repository Created.")
    else:
        print(f"Remote 'origin' exists. Proceeding to update.")

    if push_code(project_dir):
        print("Repository Updated.")
    else:
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(description="Sync a local Git project to GitHub.")
    parser.add_argument("--project-dir", required=True, help="Absolute path to the project directory.")
    args = parser.parse_args()

    sync_project(os.path.abspath(args.project_dir))

if __name__ == "__main__":
    main()