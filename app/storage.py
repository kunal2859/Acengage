import json
import os

class StorageModule:
    def __init__(self, output_dir="interviews"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def save_interview(self, interview_id, transcript, responses):
        data = {
            "interview_id": interview_id,
            "transcript": transcript,
            "structured_responses": responses
        }
        filepath = os.path.join(self.output_dir, f"{interview_id}.json")
        with open(filepath, "w") as f:
            json.dump(data, f, indent=4)
        return filepath

    def save_summary(self, interview_id, summary):
        filepath = os.path.join(self.output_dir, f"{interview_id}_summary.txt")
        with open(filepath, "w") as f:
            f.write(summary)
        return filepath
