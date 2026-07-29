# EC2 Deployment Notes

## Ubuntu / Debian

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip unzip nginx
unzip outdoor_lighting_b2b_flask_project.zip
cd outdoor_lighting_b2b
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
gunicorn -w 2 -b 0.0.0.0:5000 wsgi:app
```

## Security group

Open inbound rule:

- Type: Custom TCP
- Port: 5000
- Source: your IP or 0.0.0.0/0 for temporary demo

## Background run with nohup

```bash
nohup gunicorn -w 2 -b 0.0.0.0:5000 wsgi:app > app.log 2>&1 &
```

Stop:

```bash
pkill -f gunicorn
```
