import os


def start_project(dev_name, proj_name):
    print(f'Hi, {dev_name} dev')
    os.system(f"cd {proj_name} && uv run python manage.py runserver")
    
    
if __name__ == '__main__':
    start_project('YarBurArt', 'muzk')
