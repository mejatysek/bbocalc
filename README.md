# Cloud server price calculator

A semester project for B0B39KAJ at the Czech Technical University in Prague.
The Vue frontend sends a server configuration to a small Flask API. The prices
and operating systems are part of the original simulation.

[Open the calculator](https://bbocal.mejty.cz/) · [Frontend source](https://github.com/mejatysek/bbocalc/tree/master/frontend) · [Backend source](https://github.com/mejatysek/bbocalc/tree/master/backend)

## Run locally

Start the backend with Python 3.13 or newer and uv.

```sh
cd backend
uv sync --locked
uv run --locked flask --app calc run
```

In a second terminal, start the Vue 3 frontend with Node.js 24 and npm.

```sh
cd frontend
npm ci --ignore-scripts
npm run dev
```

Vite uses the local API at http://127.0.0.1:5000 during development.
The production build uses https://be.bbocal.mejty.cz. The API provides
`GET /os` and `POST /price`.

## Build

Run `npm run build` inside `frontend/` to create the static site in
`frontend/dist/`. The frontend uses Vue 3, Bootstrap 5 and Vite.
