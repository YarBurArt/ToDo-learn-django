# Django-ToDo:learn

![image](https://images.unsplash.com/photo-1562841609-5a5e39a7d28d?ixlib=rb-4.0.3&ixid=MnwxMjA3fDB8MHxwaG90by1wYWdlfHx8fGVufDB8fHx8&auto=format&fit=crop&w=1470&q=80)

Todo ...

## Project description

Todo is a to-do list application that allows users to create a list of tasks that they need to complete. The project also includes several microservices, such as weather, check-in and blogging. A full CRUD is found in various forms. 

There is also a frontend on react with dynamic loading from DMR, but it's done in an interesting way for the purpose of understanding react.

I leave some mistakes just to figure out how to solve them effectively and learn new things.

## Install

To work with the project, you will need to:

1. Install Python 3.15t and uv on your computer

1,5. Create a virtual environment via uv sync (although I find it more convenient via konda)

2. Clone the repository into a local folder on your computer:


`git clone https://github.com/YarBurArt/ToDo-learn-django.git`

_OR SSH_ 

`git clone git@github.com:YarBurArt/ToDo-learn-django.git`

3. Install all dependencies by running the following commands:


`cd ToDo-learn-django`

`uv sync`

`cd muzk/frontend && bun install --frozen-lockfile && bun run build`

## Using

To start the server, execute

`cd muzk`

`uv run python manage.py runserver`

Open your browser and go to the address http://127.0.0.1:8000/

If you chose a different port outside of debug, change the backend baseUrl in frontend/constants.js

API docs: [docs/api.md](docs/api.md)

## Docker / Podman

`podman build -t muzk .`

`podman run --rm -p 8000:8000 -v muzk-data:/data muzk`

`docker build -t muzk .`

`docker run --rm -p 8000:8000 -v muzk-data:/data muzk`

## TODO
- normal design
- optimization 
- linking account and notes 
- test coverage

If you find any bugs or want to suggest new features, please create a new issue (but this only concerns critical bugs)
