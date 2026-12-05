import os
print("Current dir:", os.getcwd())
print("Files in current dir:", os.listdir('.'))
if os.path.exists('inputs'):
    print("Files in inputs:", os.listdir('inputs'))
if os.path.exists('..'):
    print("Files in parent dir:", os.listdir('..'))
