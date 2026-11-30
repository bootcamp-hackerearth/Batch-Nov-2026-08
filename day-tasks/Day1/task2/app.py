def verify_setup(trainee_name: str, task_id: str) -> str:
    return f"[SUCCESS] {trainee_name} completed {task_id} on branch feature/repo-setup."

if __name__ == "__main__":
    print(verify_setup("Kiruthihashree", "S1-T02 / RET-CP-02"))
