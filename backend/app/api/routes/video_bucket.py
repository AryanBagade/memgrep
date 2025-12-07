import boto3
from io import BytesIO
from PIL import Image
import os
from dotenv import load_dotenv

load_dotenv()

class VideoBucket:
    def __init__(self):
        self.s3name = os.environ.get('S3_NAME')
        self.s3_client = boto3.client('s3')

    def put_frame(self, local_file_path: str, frame_number: int) -> str:
        """
        Uploads a frame image to S3 and returns the S3 Key.
        """
        frame_name = f"frame_{frame_number:05d}.jpg"
        s3_key = f"{frame_name}" 
        
        print(f"Uploading {local_file_path} to s3:/{self.s3name}/{s3_key}")

        self.s3_client.upload_file(
            local_file_path, 
            self.s3name, 
            s3_key
        )
        return s3_key

    def get_frame(self, frame_number: int) -> Image.Image:
        """
        Downloads a frame image from S3 and returns it as a PIL Image object.
        """
        frame_name = f"frame_{frame_number:05d}.jpg"
        s3_key = f"{frame_name}"

        print(f"Downloading s3://{self.s3name}/{s3_key} as PIL Image")

        # Download directly to memory
        buffer = BytesIO()
        self.s3_client.download_fileobj(
            self.s3name,
            s3_key,
            buffer
        )
        buffer.seek(0)
        return Image.open(buffer)

if __name__ == '__main__':
    import matplotlib.pyplot as plt
    bucket = VideoBucket()
    bucket.put_frame('loveandlighttv.jpg', 0)
    plt.imshow(bucket.get_frame(0))
    plt.show()
    bucket.s3_client.delete_object(
        Bucket='xai-video-bucket',
        Key='frame_00000.jpg'
    )