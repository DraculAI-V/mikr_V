from fastapi import APIRouter, Query, HTTPException, Depends
import requests
from core.dependencies import ALFRESCO_URL, ADMIN_AUTH, admin_headers, extract_uuid, logger
# from verify_main import verify_token

router=APIRouter()

@router.post("/api/dms/create-user")
def create_user(username: str, password: str, first_name: str, last_name: str, email: str):
# def create_user(username: str, password: str, first_name: str, last_name: str, email: str, user = Depends(verify_token)):
    """
    Create a new user in Alfresco.
    Note: CMIS does not support user creation directly, so this uses the REST API.
    """
    try:
        url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/people"
        payload = {
            "id": username,
            "firstName": first_name,
            "lastName": last_name,
            "email": email,
            "password": password
        }
        response = requests.post(url, json=payload, auth=ADMIN_AUTH)
        if response.status_code == 201:
            return {"message": "User created successfully!", "user": response.json()}
        else:
            raise HTTPException(status_code=response.status_code, detail=response.json())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/api/dms/grant-permissions")
def grant_permissions(
    node_id: str = Query(..., description="Node ID of the file or folder (nodeRef or UUID)(334e0f92-00ff-4aa5-af58-86bb4c989c97)"),
    username: str = Query(..., description="Username to grant or revoke permissions for"),
    permission: str = Query(
        ...,
        description="Permission to grant or revoke. Options:\n"
                   "- Consumer: Can view content but cannot edit or delete.\n"
                   "- Contributor: Can add new content but cannot edit or delete existing content.\n"
                   "- Editor: Can view and edit content but cannot delete.\n"
                   "- Collaborator: Can view, edit, and delete content.\n"
                   "- Coordinator: Can create, edit, move, delete content, and manage permissions.\n"
                   "- Remove: Remove all permissions for the user."
    )
):
# def grant_permissions(
#     node_id: str = Query(..., description="Node ID of the file or folder (nodeRef or UUID)(334e0f92-00ff-4aa5-af58-86bb4c989c97)"),
#     username: str = Query(..., description="Username to grant or revoke permissions for"),
#     permission: str = Query(
#         ...,
#         description="Permission to grant or revoke. Options:\n"
#                    "- Consumer: Can view content but cannot edit or delete.\n"
#                    "- Contributor: Can add new content but cannot edit or delete existing content.\n"
#                    "- Editor: Can view and edit content but cannot delete.\n"
#                    "- Collaborator: Can view, edit, and delete content.\n"
#                    "- Coordinator: Can create, edit, move, delete content, and manage permissions.\n"
#                    "- Remove: Remove all permissions for the user."
#     ),
#     user = Depends(verify_token)
# ):
    try:
        node_uuid = extract_uuid(node_id)

        node_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_uuid}?include=permissions"
        node_response = requests.get(node_url, headers=admin_headers)

        if node_response.status_code != 200:
            raise HTTPException(
                status_code=node_response.status_code,
                detail=f"Node not found: {node_uuid}. Response: {node_response.text}"
            )

        node_data = node_response.json()
        current_permissions = node_data.get("entry", {}).get("permissions", {})

        # Get the current locally set permissions (if any)
        locally_set = current_permissions.get("locallySet", [])

        # Check if the user already has a permission and remove it
        locally_set = [perm for perm in locally_set if perm["authorityId"] != username]

        # If the permission is "Remove", skip adding a new permission
        if permission.lower() != "remove":
            new_permission = {
                "authorityId": username,
                "name": permission,  # Use the Alfresco permission directly
                "accessStatus": "ALLOWED"
            }
            locally_set.append(new_permission)

        # Update the node's permissions
        update_url = f"{ALFRESCO_URL}/api/-default-/public/alfresco/versions/1/nodes/{node_uuid}"
        payload = {
            "permissions": {
                "isInheritanceEnabled": current_permissions.get("isInheritanceEnabled", True),
                "locallySet": locally_set
            }
        }

        response = requests.put(update_url, headers=admin_headers, json=payload)

        if response.status_code == 200:
            simplified_response = {
                "node_id": node_uuid,
                "username": username,
                "action": "Permissions removed" if permission.lower() == "remove" else "Permissions granted",
                "permission": None if permission.lower() == "remove" else permission
            }
            return {"message": "Operation completed successfully!", "response": simplified_response}
        else:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Failed to update permissions. Response: {response.text}"
            )

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error updating permissions: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")