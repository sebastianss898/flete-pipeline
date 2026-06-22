import boto3
import sys
import os
from datetime import datetime
from botocore.exceptions import ClientError

sys.path.append(os.path.join(os.path.dirname(__file__), "../"))
from config import MINIO_ENDPOINT, MINIO_ACCESS_KEY, MINIO_SECRET_KEY, BUCKET_NAME

def get_minio_client():
    return boto3.client(
        "s3",
        endpoint_url=MINIO_ENDPOINT,
        aws_access_key_id=MINIO_ACCESS_KEY,
        aws_secret_access_key=MINIO_SECRET_KEY,
    )

def ensure_bucket(client, bucket_name: str):
    """Crea el bucket si no existe."""
    try:
        client.head_bucket(Bucket=bucket_name)
        print(f"✅ Bucket '{bucket_name}' ya existe")
    except ClientError:
        client.create_bucket(Bucket=bucket_name)
        print(f"✅ Bucket '{bucket_name}' creado")

def upload_csv_to_minio(local_path: str):
    client = get_minio_client()
    ensure_bucket(client, BUCKET_NAME)

    nombre_archivo = os.path.basename(local_path)
    fecha_hoy = datetime.now().strftime("%Y-%m-%d")
    key = f"raw/{fecha_hoy}/{nombre_archivo}"  # organiza por fecha, como en un data lake real

    client.upload_file(local_path, BUCKET_NAME, key)
    print(f"✅ Archivo subido a MinIO: s3://{BUCKET_NAME}/{key}")

if __name__ == "__main__":
    ruta_csv = os.path.join(os.path.dirname(__file__), "../../data/raw/fletes_enero.csv")
    upload_csv_to_minio(ruta_csv)