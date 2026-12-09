
import os
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import AzureError


def upload_file_to_azure(file_path, container_name, blob_name=None):
    if not os.path.isfile(file_path):
        return {"success": False, "message": "File not found"}

    connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")

    if not connection_string:
        return {
            "success": False,
            "message": "Azure credentials are not configured"
        }

    if blob_name is None:
        blob_name = os.path.basename(file_path)

    try:
        service = BlobServiceClient.from_connection_string(
            connection_string
        )

        container = service.get_container_client(container_name)

        if not container.exists():
            container.create_container()

        blob = container.get_blob_client(blob_name)

        with open(file_path, "rb") as file:
            blob.upload_blob(file, overwrite=True)

        return {
            "success": True,
            "message": "File uploaded to Azure Blob Storage successfully",
            "blob_name": blob_name
        }

    except AzureError as error:
        return {
            "success": False,
            "message": str(error)
        }
