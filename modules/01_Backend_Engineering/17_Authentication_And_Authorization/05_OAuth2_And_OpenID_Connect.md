# OAuth 2.0 and OpenID Connect

## Start with the real-world problem

Imagine you install a travel-planning app.

The app wants to show your Google Calendar events so it can avoid suggesting trips during your meetings.

The travel app should not ask for or store your Google password. Instead:

1. Google signs you in.
2. You decide whether to allow the travel app to read your calendar.
3. Google gives the travel app a limited access token.
4. The travel app sends that token when calling Google's Calendar API.
5. Google checks the token before returning your calendar data.

This is the basic idea behind OAuth 2.0.

## OAuth 2.0 in one sentence

OAuth 2.0 answers:

> What is this application allowed to access?

It is mainly about delegated permission. A user gives an application limited access without sharing the user's password.

## OpenID Connect in one sentence

OpenID Connect, usually called OIDC, answers:

> Who is the user that just signed in?

OIDC adds identity information to OAuth 2.0. OAuth 2.0 gives permission to access an API; OIDC helps an application know who authenticated.

| Protocol | Main question | Example |
|---|---|---|
| OAuth 2.0 | What may this app access? | Travel app may read calendar events |
| OpenID Connect | Who signed in? | The signed-in user is Lalit |

## The four important participants

Using the travel app example:

| Technical name | Real-world meaning |
|---|---|
| Resource owner | You, the calendar owner |
| Client | The travel-planning app |
| Authorization server | Google login and consent service |
| Resource server | Google Calendar API |

The authorization server issues tokens. The resource server protects the actual API data.

## Simple login and permission flow

For a browser or mobile app:

1. The travel app sends you to Google's login page.
2. You sign in directly with Google.
3. Google asks whether to allow the app to read your calendar.
4. You approve or reject the request.
5. Google sends the app a temporary authorization code.
6. The app exchanges that code for tokens.
7. The app uses the access token to call the Calendar API.

The app never receives your Google password.

## Authorization code is not the access token

The authorization code is a temporary handoff value:

authorization code -> exchanged once -> access token

The code is short-lived and should be used only once. The access token is what the app sends to the API:

    GET /calendar/events
    Authorization: Bearer <access-token>

## Why PKCE is used

PKCE protects the temporary authorization code.

1. The app creates a secret random value.
2. It sends a transformed version of that value to Google.
3. Google later sends back the authorization code.
4. The app must provide the original secret value to exchange the code.
5. If an attacker steals only the code, the attacker still cannot exchange it.

PKCE is especially important for mobile and browser applications, where a client secret cannot safely be hidden.

## Access token versus ID token

These tokens are not interchangeable.

| Token | Used by | Purpose |
|---|---|---|
| Access token | API/resource server | Proves permission to call an API |
| ID token | Client application | Describes the user who signed in |
| Refresh token | Authorization server | Requests a new access token |

For example:

- The travel app uses the ID token to learn that Lalit signed in.
- The travel app sends the access token to the Calendar API.
- The travel app sends the refresh token only to Google to obtain a new access token.

An API should not accept an ID token as if it were an access token.

## Scopes are limited permissions

A scope describes what the application may do:

    calendar:read
    calendar:write
    profile:read

The travel app may request calendar:read, but Google decides whether to grant it.

The app should request only what it needs. If it only needs to view events, it should not request permission to delete or modify events.

## What the API checks

When the Calendar API receives an access token, it checks things such as:

- Was this token issued by a trusted identity provider?
- Is it intended for this API?
- Has it expired?
- Does it contain the required scope?
- Which user or service does it represent?
- Is that user allowed to access this particular resource?

A successful login does not automatically give access to every API or every record.

## What are state and nonce?

These are random safety values used during login.

- state helps the app confirm that the login response belongs to the login request it started.
- nonce helps the app confirm that the returned identity token belongs to the same login attempt.

The app creates them before redirecting the user and verifies them when the user returns.

## Service-to-service example

Suppose an invoice service needs to call a reporting API. There is no human user.

The invoice service:

1. authenticates itself with the authorization server;
2. receives an access token;
3. sends the token to the reporting API;
4. the reporting API validates the token and the requested scope.

This is commonly called the client-credentials flow. The token represents the invoice service, not a person.

## Refresh tokens and logout

Access tokens are usually short-lived. When one expires, the client uses a refresh token to request a new access token.

Refresh tokens need stronger protection because they can create future access tokens.

Logout may involve:

- clearing the application's local session;
- revoking the refresh-token session;
- ending the identity-provider session.

Simply deleting a token from the client does not invalidate a stolen copy immediately.

## Common mistakes

- Asking an application to collect the user's password.
- Confusing OAuth 2.0 permission with OIDC user identity.
- Sending an ID token to an API instead of an access token.
- Skipping PKCE for public clients.
- Failing to validate state or nonce.
- Requesting unnecessarily broad scopes.
- Putting client secrets in browser or mobile code.
- Assuming logout instantly invalidates every access token.
