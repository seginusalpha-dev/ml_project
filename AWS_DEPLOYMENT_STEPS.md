# Deploying the Movie Recommendation System to AWS

This guide covers the simplest and most cost-effective way to get your Dockerized recommendation API running on AWS using an EC2 (Elastic Compute Cloud) instance.

## Prerequisites
1. **AWS Account**: You must be able to log in to the AWS Management Console.
2. **GitHub Repository (Optional but recommended)**: Push your `movie-recommendation-clustering-system` folder to GitHub to easily pull it onto the server.

---

## Step 1: Launch an EC2 Instance
1. Log in to the [AWS Management Console](https://console.aws.amazon.com/).
2. Navigate to **EC2** from the Services menu and click **Launch Instance**.
3. **Name**: `Movie-Recommender-API`
4. **AMI (Amazon Machine Image)**: Select **Ubuntu Server 22.04 LTS**.
5. **Instance Type**: Because the clustering logic (`app.py`) requires a bit of memory on startup to hold the sparse matrices, a `t2.small` or `t3.small` (2GB RAM) is highly recommended. (A `t2.micro` with 1GB RAM might freeze during the TF-IDF and SVD phase).
6. **Key Pair**: Click "Create new key pair", name it `aws-key`, choose `RSA` and `.pem`. Download it and keep it safe (you need it to SSH into the server).
7. **Network Settings**:
   - Check **Allow SSH traffic from Anywhere** (Port 22)
   - Check **Allow HTTP traffic from the internet** (Port 80)
   - *Important*: Click "Edit" on network settings, click "Add security group rule", set Type to **Custom TCP**, and set Port range to **8000**. Source: Anywhere (0.0.0.0/0). This allows access to FastAPI.
8. Click **Launch Instance**.

---

## Step 2: Connect to your Server
Wait a couple of minutes for the instance state to become `Running`.
1. Select your instance in the EC2 dashboard and copy its **Public IPv4 address**.
2. Open your terminal (PowerShell or Git Bash) on your local computer where your `.pem` key was downloaded.
3. Fix key permissions (Windows/Linux) and SSH into the server:
   ```bash
   ssh -i "aws-key.pem" ubuntu@<YOUR_PUBLIC_IP>
   ```
   *(Say `yes` if it asks about the fingerprint).*

---

## Step 3: Install Docker on the EC2 Server
Once you are logged into the Ubuntu terminal on AWS, run these commands to install Docker:
```bash
sudo apt update
sudo apt install docker.io docker-compose -y
sudo systemctl start docker
sudo systemctl enable docker
# Add the 'ubuntu' user to the docker group so you don't need 'sudo' every time
sudo usermod -aG docker ubuntu
```
*(You may need to log out `exit` and SSH back in for the group change to take effect).*

---

## Step 4: Transfer Your Code
The easiest way is to clone your GitHub repository:
```bash
git clone https://github.com/YourUsername/movie-recommendation-clustering-system.git
cd movie-recommendation-clustering-system
```
*(Alternatively, you can use `scp` from your local machine to copy the folder directly to the server, but GitHub is easier).*

---

## Step 5: Build and Run the Docker Container
Inside your project folder on the EC2 server, build the Docker image:

```bash
docker build -t movie-recommender-api .
```
*This will take 2-5 minutes as it installs pandas, scikit-learn, etc.*

Run the container in detached mode (`-d`), mapping port 8000 of the container to port 8000 of the server:
```bash
docker run -d -p 8000:8000 --name recommender_api movie-recommender-api
```

Check the logs to see it initializing the engine (doing the clustering):
```bash
docker logs -f recommender_api
```
Wait until you see `Application startup complete` and `Recommender Engine Ready!`.

---

## Step 6: Test Your API from the Frontend
Your API is now live on the internet! 

You can test it directly in your browser by visiting:
```
http://<YOUR_EC2_PUBLIC_IP>:8000/
```
*(You should see `{"message": "Welcome to the Movie Recommendation API", "status": "Ready"}`)*

To get recommendations, visit:
```
http://<YOUR_EC2_PUBLIC_IP>:8000/recommend?movie=Inception&top_n=5
```

### Next Steps for Frontend Integration:
In your React/Frontend project, you simply configure your API call to point to that endpoint:
```javascript
const response = await fetch("http://<YOUR_EC2_PUBLIC_IP>:8000/recommend?movie=Inception");
const data = await response.json();
console.log(data.recommendations);
```

> **Note on HTTP/HTTPS:** EC2 instances launch with HTTP out of the box. If your frontend website is hosted on HTTPS (like Vercel or Netlify), modern browsers will block it from accessing your HTTP AWS API (Mixed Content warning). 
> 
> To fix this for production, you should put an **API Gateway**, an **Application Load Balancer (ALB)**, or a **Nginx Reverse Proxy with Certbot** in front of your EC2 instance to grant it an HTTPS certificate.
