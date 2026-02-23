import os
import json
import shutil
from datetime import datetime

# Configuration
MASTER_POOL = "master_pool"
STATE_FILE = "state.json"

def build():
    # Load all available files from master pool
    all_files = []
    for root, dirs, files in os.walk(MASTER_POOL):
        for file in files:
            rel_path = os.path.relpath(os.path.join(root, file), MASTER_POOL)
            all_files.append(rel_path)
    
    all_files.sort() # Ensure consistent order

    # Load state
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            state = json.load(f)
    else:
        state = {"released_indices": []}

    # Identify files to release (once/twice per day)
    # For now, we release the next file in the list
    released = state["released_indices"]
    remaining = [i for i, f in enumerate(all_files) if i not in released]

    if not remaining:
        print("No more items to release.")
        return

    # Release the first available file
    next_index = remaining[0]
    file_to_release = all_files[next_index]
    
    src = os.path.join(MASTER_POOL, file_to_release)
    dst = file_to_release # Keep relative structure
    
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)
    
    # Update state
    state["released_indices"].append(next_index)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f)

    print(f"Released tool: {file_to_release}")

if __name__ == "__main__":
    build()
