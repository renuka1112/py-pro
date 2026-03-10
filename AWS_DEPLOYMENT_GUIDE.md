# CaptureMoments Photographer Booking Platform
## Deployment & AWS EC2 Setup Guide

---

## Phase 4: AWS Deployment (Hours 12–14)

This guide covers deploying the CaptureMoments platform to AWS EC2 with DynamoDB for production.

### Prerequisites
- AWS Account with appropriate permissions
- EC2 and DynamoDB access
- SSH client (PuTTY on Windows)
- Git installed locally

---

## Step 1: Create DynamoDB Table

### Via AWS Console:
1. Go to **DynamoDB** → **Tables**
2. Click **Create table**
3. Configure:
   - **Table name:** `CaptureMoments_Data`
   - **Partition key:** `PK` (String)
   - **Sort key:** `SK` (String)
   - **Billing mode:** Pay per request (recommended for flexibility)

4. Click **Create table**
5. Once created, note the **Table ARN** for IAM policy

### Data Schema (Single Table Design):

```
USER Records:
- PK: USER#{username}
- SK: PROFILE
- Attributes: user_id, username, email, password, full_name, role, created_at, status

PHOTOGRAPHER Records:
- PK: PHOTOGRAPHER
- SK: PHOTO#{id}
- Attributes: id, name, specializations, rating, hourRate, bio, status

BOOKING Records:
- PK: BOOKING#{booking_id}
- SK: CLIENT#{client_id}
- Attributes: booking_id, client_id, client_email, photographer_id, event_date, event_type, notes, status, created_at
```

---

## Step 2: Launch EC2 Instance

### Create EC2 Instance:
1. **EC2 Dashboard** → **Instances** → **Launch Instances**

2. **Application and OS Images:**
   - Select: **Amazon Linux 2023 AMI** (free tier eligible)
   - Architecture: 64-bit (x86)

3. **Instance type:**
   - **t2.micro** (free tier)

4. **Network settings:**
   - Create/select VPC
   - Enable auto-assign public IP

5. **Security Group** (Create new or modify):
   - Inbound Rules:
     - HTTP (80) from 0.0.0.0/0
     - HTTPS (443) from 0.0.0.0/0
     - SSH (22) from YOUR_IP_ONLY (for security)
   - Outbound: All traffic allowed (for package downloads)

6. **Storage:**
   - 20 GB gp2 (default, sufficient)

7. **Key Pair:**
   - Create new: `CaptureMoments-Key.pem`
   - Download and save securely

8. **Launch Instance**
   - Wait for "Running" status
   - Copy **Public IPv4 address** (you'll need this)

---

## Step 3: Create IAM Role for EC2

### Without hardcoding AWS keys:

1. **IAM Console** → **Roles** → **Create role**

2. **Select trusted entity:**
   - AWS service
   - EC2

3. **Permissions:**
   - Search: `AmazonDynamoDBFullAccess`
   - Attach policy

4. **Role name:** `CaptureMoments-DynamoDB-Role`

5. **Attach to EC2 Instance:**
   - Go to EC2 Instance
   - **Instance Details** → **Modify IAM Instance Profile**
   - Select the role created above

---

## Step 4: Server Setup (SSH into EC2)

### Connect to EC2:

```bash
# On Windows (using cmd or PowerShell):
# First, change permissions on your .pem file
icacls "C:\path\to\CaptureMoments-Key.pem" /grant:r "%username%":F

# Connect via SSH
ssh -i "C:\path\to\CaptureMoments-Key.pem" ec2-user@<PUBLIC_IP>
```

### System Updates:
```bash
sudo yum update -y
```

### Install Python & Dependencies:
```bash
# Install Python and pip
sudo yum install python3 python3-pip -y

# Install system-wide dependencies
sudo yum install git -y
```

### Clone Project Repository:
```bash
# Create app directory
mkdir -p ~/CaptureMoments
cd ~/CaptureMoments

# Clone your repository (replace with your repo URL)
# If using Git HTTPS:
git clone https://your-repo-url.git .

# Or copy files via SCP
```

### Install Python Packages:
```bash
# Create virtual environment (optional but recommended)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Gunicorn (production WSGI server)
pip install gunicorn==21.2.0
```

### Configure Environment Variables:
```bash
# Create .env file
nano .env
```

Add:
```
AWS_REGION=us-east-1
FLASK_SECRET_KEY=your-super-secret-key-change-this
FLASK_ENV=production
DYNAMODB_TABLE_NAME=CaptureMoments_Data
```

Press `Ctrl+X`, then `Y`, then `Enter` to save.

---

## Step 5: Run Application with Gunicorn

### Option A: Direct Gunicorn Command
```bash
gunicorn --bind 0.0.0.0:80 --workers 4 --worker-class sync app:app
```

Note: Might require sudo for port 80:
```bash
sudo gunicorn --bind 0.0.0.0:80 --workers 4 --worker-class sync app:app
```

### Option B: Systemd Service (Recommended for Production)

Create service file:
```bash
sudo nano /etc/systemd/system/capturemoments.service
```

Add:
```ini
[Unit]
Description=CaptureMoments Booking Platform
After=network.target

[Service]
User=ec2-user
WorkingDirectory=/home/ec2-user/CaptureMoments
ExecStart=/home/ec2-user/CaptureMoments/venv/bin/gunicorn \
    --bind 0.0.0.0:80 \
    --workers 4 \
    --worker-class sync \
    --timeout 60 \
    app:app
Restart=always
RestartSec=10
Environment="PATH=/home/ec2-user/CaptureMoments/venv/bin"

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable capturemoments.service
sudo systemctl start capturemoments.service

# Check status
sudo systemctl status capturemoments.service

# View logs
sudo journalctl -u capturemoments.service -f
```

---

## Step 6: Verify Deployment

### Test endpoints:
```bash
# Health check
curl http://<PUBLIC_IP>/health

# Access web interface
# Open browser: http://<PUBLIC_IP>
```

### Check DynamoDB connectivity:
```bash
# SSH into EC2 and run a quick Python test
python3 << EOF
import boto3
from botocore.exceptions import ClientError

try:
    dynamodb = boto3.resource('dynamodb', region_name='us-east-1')
    table = dynamodb.Table('CaptureMoments_Data')
    table.load()
    print("✓ Successfully connected to DynamoDB")
except ClientError as e:
    print(f"✗ Connection failed: {e}")
EOF
```

---

## Step 7: Optional - Setup Nginx Reverse Proxy

For better performance and security:

```bash
sudo yum install nginx -y

# Configure Nginx
sudo nano /etc/nginx/conf.d/capturemoments.conf
```

Add:
```nginx
upstream capturemoments {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name _;
    client_max_body_size 10M;

    location / {
        proxy_pass http://capturemoments;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /home/ec2-user/CaptureMoments/static/;
        expires 30d;
    }
}
```

Start Nginx:
```bash
sudo systemctl start nginx
sudo systemctl enable nginx
```

---

## Step 8: Domain Setup (Optional)

### Route53 (if using AWS DNS):
1. Create hosted zone for your domain
2. Add A record pointing to EC2 public IP
3. Update Nginx `server_name` with domain

### CloudFront (Optional CDN):
1. Create CloudFront distribution
2. Point to ALB/Nginx
3. Enable HTTPS with ACM certificate

---

## Step 9: Monitoring & Logs

### CloudWatch Setup:
```bash
# Install CloudWatch agent
wget https://s3.amazonaws.com/amazoncloudwatch-agent/amazon_linux/amd64/latest/amazon-cloudwatch-agent.rpm
sudo rpm -U ./amazon-cloudwatch-agent.rpm
```

### Application Logs:
```bash
# View Gunicorn/systemd logs
sudo journalctl -u capturemoments.service -n 50 -f

# View Nginx logs
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log
```

---

## Step 10: Security Hardening

### Enable HTTPS:
```bash
# Install Certbot for Let's Encrypt
sudo yum install certbot python3-certbot-nginx -y

# Get certificate
sudo certbot certonly --nginx -d yourdomain.com
```

### Update Security Group:
- Restrict SSH to your IP only (not 0.0.0.0/0)
- Add HTTPS (443) rule

### Database Security:
- Enable DynamoDB encryption at rest
- Enable point-in-time recovery
- Set up CloudTrail logging for audit

---

## Architecture Summary

```
┌──────────────────────────────────────┐
│   Internet Users                     │
└──────────────────┬───────────────────┘
                   │ HTTP/HTTPS:80,443
                   ▼
        ┌──────────────────────┐
        │   AWS EC2 Instance   │
        │  (Amazon Linux 2023) │
        │  - Nginx (Proxy)     │
        │  - Gunicorn (WSGI)   │
        │  - Flask (App)       │
        └──────────┬───────────┘
                   │ boto3 SDK
                   ▼
        ┌──────────────────────┐
        │   AWS DynamoDB       │
        │ CaptureMoments_Data  │
        │  - Users             │
        │  - Bookings          │
        │  - Photographers     │
        └──────────────────────┘
```

---

## Troubleshooting

### Port 80/443 Permission Denied
```bash
# Either use sudo or change Gunicorn to port 8000 + use Nginx proxy
sudo gunicorn --bind 0.0.0.0:80 app:app
```

### DynamoDB Access Denied
```bash
# Verify IAM role is attached to EC2 instance
# Check role has AmazonDynamoDBFullAccess policy
```

### Gunicorn Not Starting
```bash
# Check logs
sudo journalctl -u capturemoments.service -n 20

# Test locally
cd ~/CaptureMoments
gunicorn --bind 0.0.0.0:5000 app:app
```

### Application Not Accessible
```bash
# Check security group allows port 80
# Check EC2 instance is running
# Verify public IP is correct
# Check firewall rules
sudo firewall-cmd --list-all
```

---

## Performance Tips

### For Production:
1. **Increase Gunicorn Workers:** `--workers 8-16` (based on CPU cores)
2. **Enable Gzip:** In Nginx config for static compression
3. **DynamoDB Capacity:** Use on-demand or provision based on load
4. **CloudFront:** Cache static assets
5. **Auto-scaling:** Set up EC2 auto-scaling group

### Monitoring:
- CloudWatch: Monitor EC2 CPU, memory, network
- DynamoDB Metrics: Consumed capacity, throttling
- Application Logs: Log errors and slow queries

---

## Cost Estimate (Monthly)

| Service | Details | Cost |
|---------|---------|------|
| EC2 | t2.micro (free tier first year, then ~$8) | $8 |
| DynamoDB | On-demand pricing (if low usage) | <$1 |
| Data Transfer | Outbound (varies) | <$1 |
| **Total** | | ~**$10** |

---

## Next Steps

1. **Test all user flows:** Register → Login → Browse Photographers → Book
2. **Set up monitoring:** CloudWatch dashboards
3. **Implement CI/CD:** GitHub Actions → EC2 deployment
4. **Add SSL/TLS:** Let's Encrypt certificates
5. **Database backups:** DynamoDB point-in-time recovery
6. **Load testing:** Verify platform handles concurrent bookings

---

## Support & Updates

For AWS service updates:
- Check [AWS Status Page](https://status.aws.amazon.com/)
- Subscribe to AWS SNS notifications
- Review CloudTrail logs regularly

---

**Happy Deploying! 🚀**
