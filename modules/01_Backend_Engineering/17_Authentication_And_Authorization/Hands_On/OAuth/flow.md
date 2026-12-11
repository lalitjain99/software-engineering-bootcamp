# OAuth/OIDC Flow

## Actors
- User
- Client application
- Authorization server
- Resource server

## Authorization Flow
1. client navigates the user to authorization server such as Google.
2. The authorization server authenticates the user and asks for consent.
3. The authorization server sends the short-lived authorization code to the client through its registered redirect URI.
4. The client exchanges the code at the authorization server’s token endpoint.
   The request commonly includes:
   - authorization code
   - client ID
   - redirect URI
   - PKCE verifier
5. The client receives the access token and ID token.
6. Client sends the access token to resource server.
7. The resource server validates the access token, usually including its signature, expiry, audience, and scopes. It should not use the ID token for API authorization.
8. The ID token is intended for the client application. It tells the client who authenticated, while the access token grants API access.

## Token Responsibilities
- Authorization code: Temporary exchange value 
- Access token: It grants access according to the requested scopes
- ID token: Information about the authenticated user