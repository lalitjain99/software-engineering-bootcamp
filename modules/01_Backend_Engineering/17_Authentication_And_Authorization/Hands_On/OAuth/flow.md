# OAuth/OIDC Flow

## Actors
- User
- Client application
- Authorization server
- Resource server

## Authorization Flow
1. client navigates the user to authentication server such as Google.
2. Authorization server authenticate user and ask user for the consent
3. Authorization server share a short lived authorization code back to client
4. The client exchange that code for access token (used for API call) and ID token (used to identify user)
5. Client sends the access token to resource server.
6. Resource server then validate access token and sends the protected data.

## Token Responsibilities
- Authorization code: Temporary exchange value shared by the authentication server to the client which client shared with token endpoint to request access token and id token
- Access token: Permission to access an API
- ID token: Information about the authenticated user