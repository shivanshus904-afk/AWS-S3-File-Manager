# ☁️ AWS S3 File Manager

A Python CLI tool to manage AWS S3 buckets and files using **Boto3** — upload, download, list, delete, and generate pre-signed URLs from your terminal.

## 🚀 Features

- ✅ Create and delete S3 buckets
- ✅ Upload files from local disk to S3
- ✅ Download files from S3 to local disk
- ✅ List bucket contents with file sizes and timestamps
- ✅ Delete individual files or entire buckets
- ✅ Generate pre-signed URLs for temporary file sharing
- ✅ Pagination support for buckets with many files

## 🛠️ Tech Stack

- Python 3.x
- `boto3` (AWS SDK for Python)
- AWS S3

## 📦 Installation

```bash
git clone https://github.com/YOUR_USERNAME/aws-s3-manager.git
cd aws-s3-manager
pip install boto3
```

## ⚙️ AWS Setup

You need AWS credentials configured. Two options:

**Option 1 — AWS CLI (recommended):**
```bash
pip install awscli
aws configure
# Enter: Access Key ID, Secret Key, Region, Output format
```

**Option 2 — Environment variables:**
```bash
export AWS_ACCESS_KEY_ID=your_key
export AWS_SECRET_ACCESS_KEY=your_secret
export AWS_DEFAULT_REGION=us-east-1
```

Then run:
```bash
python s3_manager.py
```

## 📸 Sample Output

```
=== AWS S3 File Manager ===

  Connected to AWS S3 (us-east-1)

  BUCKET NAME                              CREATED
  ────────────────────────────────────────────────────────────
  my-app-assets                            2024-01-15
  my-backup-bucket                         2024-03-22

  Uploading 'report.pdf' (245,120 bytes) → s3://my-app-assets/report.pdf
  [OK] Upload complete.
```

## 🔐 Security Notes

- Never hardcode AWS credentials in your code
- Use IAM roles with least-privilege permissions
- Pre-signed URLs expire — default is 1 hour

## 🗺️ Roadmap

- [ ] Folder/directory sync (like `aws s3 sync`)
- [ ] Progress bar for large file uploads
- [ ] Encryption at rest toggle
- [ ] S3 lifecycle policy manager

## 💡 What I Learned

- Learned how AWS S3 works for cloud storage
- Understood how to upload and manage files using code
- Gained experience with AWS SDK and authentication

## 🚧 Challenges Faced

- Setting up AWS credentials securely
- Understanding bucket permissions and access control
- Handling file upload and download errors

## Future Improvements
- Add web-based UI for easier file management
- Implement user authentication system
- Enable file sharing with secure links

## 📄 License

MIT License

---
*Built while learning cybersecurity and cloud concepts*
