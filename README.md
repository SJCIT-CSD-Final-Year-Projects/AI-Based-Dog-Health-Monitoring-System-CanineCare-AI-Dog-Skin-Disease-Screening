# CanineCare AI

AI-assisted dog skin disease screening project with a Django web application and
training/analysis notebooks.

## Run the web application

```powershell
cd webapp
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open `http://127.0.0.1:8000/`. Optional API integrations require local environment
variables; do not commit `.env` files.

See [webapp/README.md](webapp/README.md) for application features and configuration.
The dataset, trained model weights, generated results, and local media/database files
are intentionally excluded from this source-only repository snapshot.
