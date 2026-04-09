# SafeLine WAF Deployment Guide (Mac + Docker)

This guide walks you through deploying the Chaitin SafeLine Web Application Firewall (WAF) via Docker on your Mac, and configuring it to act as a Reverse Proxy protecting your locally running Flask Lab.

This architecture explicitly demonstrates **Host Protection via Containerized WAF** perfectly fitting the "Defense-in-Depth" architectural model.

---

## Prerequisite: Start the Flask Application
Before deploying the WAF, ensure your vulnerable Flask application is running on your Mac host.

1. Open a terminal to this project directory.
2. Set up a Python virtual environment to avoid macOS system restrictions, install prerequisites, and run the app:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python3 app.py
   ```
3. The application should now be running on `http://127.0.0.1:5050/`. You can navigate here to test the `' OR 1=1 --` bypass directly (Unprotected).

---

## Step 1: Install SafeLine Community Edition

SafeLine Community Edition instances are deployed using Docker. This ensures safe separation of infrastructure.

1. Open a *new* terminal window.
2. Create a clean installation directory:
   ```bash
   mkdir -p ~/safeline-waf
   cd ~/safeline-waf
   ```
3. Execute the official installation script provided by Chaitin (SafeLine creators):
   ```bash
   bash -c "$(curl -fsSLk https://waf-ce.chaitin.cn/release/latest/setup.sh)"
   ```
   > **Note:** If you are asked to provide an installation directory during the script, hitting `Enter` to use the default is safe.
4. Wait for Docker Compose to pull the necessary backend containers (Tengine, Management Node, Postgres, Redis).

---

## Step 2: Access the SafeLine Admin Dashboard

Once the installation finishes, SafeLine will output an Admin URL, Username, and Password (an OTP setup might also initiate).

1. Navigate to the Admin Dashboard (usually `https://127.0.0.1:9443/`). You may need to accept the self-signed certificate warning.
2. Log in using the credentials provided during the installation (`admin` by default, or you might need to use the `safeline` CLI to reset it if missed).

---

## Step 3: Configure SafeLine as a Reverse Proxy

We must tell SafeLine to listen for incoming traffic, inspect it, and then proxy "clean" traffic to our Flask application.
Wait! Since SafeLine is running *inside* Docker, and Flask is running on your *Mac Host*, Docker needs to route traffic out to the host. We use `host.docker.internal`.

1. In the SafeLine Dashboard, navigate to **Sites** -> **Add Site**.
2. **Domain Name:** Leave blank or type `*` (listen for all traffic).
3. **Port:** Check **HTTP** and set the port to `80` (or `8080` if 80 is taken on your Mac).
4. **Upstream Server:** This is the critical step. Enter:
   `http://host.docker.internal:5050`
5. **Save** the configuration.

SafeLine is now listening on Port `80` with its WAF engine inline, passing traffic to Flask on `5050`.

---

## Step 4: Validate the Architecture

You should now have *two paths* to your application, creating a perfect Before/After test case:

### **Path A: The Unprotected Vector (Direct to Flask)**
- Go to `http://127.0.0.1:5050/`
- Try the payload: `admin' OR 1=1 --`
- **Result:** You will bypass the login page. The Flask route executes it directly.

### **Path B: The WAF Validated Vector (Proxied through SafeLine)**
- Go to `http://127.0.0.1:80/` (or `8080` depending onStep 3)
- Try the payload: `admin' OR 1=1 --`
- **Result:** You will be confronted with a **SafeLine Block Page**. The malicious payload never even reaches the Flask application. 

### **The SIEM Dashboard (Visual Evidence)**
- Go back to the SafeLine Admin Dashboard (`https://127.0.0.1:9443/`).
- Navigate to the **Events** or **Dashboard** tab.
- Take a screenshot of the detected SQL Injection attack attempting to hit the route. This is your "SIEM visual" for the report, proving you have visibility into attacks at the infrastructure level.
