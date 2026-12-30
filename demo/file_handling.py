from pathlib import Path





# scores_file=Path("/home/ni8stalker/SKILL_ASSIST/project_git/Batch-Nov-2026-08/demo/scores.txt")

# with open(scores_file, 'r') as f:
#     a=[a.strip() for  a in f.readlines()]
# print(a)




class FileManager:
    def __init__(self ,path):
        self.path=path

    def __enter__(self):
        self.file=open(self.path, 'r')
        print(" opened successfully", self.file.closed)
        return self.file
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.file:
            self.file.close()
        print("closed automatically", self.file.closed)
    

score_file=Path("/home/ni8stalker/SKILL_ASSIST/project_git/Batch-Nov-2026-08/demo/scores.txt")
with FileManager(score_file) as f:
    a=f.readlines()
print(a)


