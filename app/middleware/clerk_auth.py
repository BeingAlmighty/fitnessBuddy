import jwt
import httpx
import time
from jwt import PyJWTError, ExpiredSignatureError
from functools import lru_cache
from typing import Dict, Any
from app.config.settings import get_settings
from app.utils.errors import AuthenticationError
from app.utils.logger import get_logger

logger = get_logger(__name__)


class ClerkJWKSClient:
    def __init__(self, jwks_url: str):
        self.jwks_url = jwks_url
        self._jwks = None
        self._last_fetch = 0
        self._ttl = 300  # 5 minutes

    def _fetch_jwks(self) -> Dict[str, Any]:
        now = time.time()
        if self._jwks and (now - self._last_fetch < self._ttl):
            return self._jwks

        try:
            with httpx.Client() as client:
                resp = client.get(self.jwks_url, timeout=10.0)
                resp.raise_for_status()
                self._jwks = resp.json()
                self._last_fetch = now
                logger.debug("Fetched JWKS")
                return self._jwks
        except Exception as e:
            logger.error(f"Failed to fetch JWKS: {e}")
            raise AuthenticationError("Failed to fetch JWKS")

    def get_signing_key(self, kid: str) -> Dict[str, Any]:
        jwks = self._fetch_jwks()

        for key in jwks.get("keys", []):
            if key.get("kid") == kid:
                return key

        logger.warning(f"Signing key not found for kid: {kid}")
        raise AuthenticationError("Invalid token")


@lru_cache(maxsize=1)
def get_jwks_client() -> ClerkJWKSClient:
    settings = get_settings()
    return ClerkJWKSClient(jwks_url=settings.clerk_jwks_url)


def verify_clerk_token(token: str) -> Dict[str, Any]:
    settings = get_settings()
    jwks_client = get_jwks_client()

    try:
        header = jwt.get_unverified_header(token)
        kid = header.get("kid")

        if not kid:
            logger.warning("Token missing kid")
            raise AuthenticationError("Invalid token")

        signing_key = jwks_client.get_signing_key(kid)
        key = jwt.algorithms.RSAAlgorithm.from_jwk(signing_key)

        payload = jwt.decode(
            token,
            key,
            algorithms=["RS256"],
            issuer=settings.clerk_issuer_url,
            options={"verify_aud": False},  # set audience if available
        )

        logger.debug(f"Token verified for sub={payload.get('sub')}")
        return payload

    except ExpiredSignatureError:
        logger.warning("Expired token")
        raise AuthenticationError("Token expired")
    except jwt.InvalidIssuerError:
        logger.warning("Invalid issuer")
        raise AuthenticationError("Invalid token")
    except jwt.InvalidSignatureError:
        logger.warning("Invalid signature")
        raise AuthenticationError("Invalid token")
    except PyJWTError as e:
        logger.warning(f"JWT error: {e}")
        raise AuthenticationError("Invalid token")
    except AuthenticationError:
        raise
    except Exception:
        logger.exception("Unexpected verification error")
        raise AuthenticationError("Token verification failed")


def extract_clerk_id(token_payload: Dict[str, Any]) -> str:
    clerk_id = token_payload.get("sub")
    if not clerk_id:
        logger.warning("Token missing sub claim")
        raise AuthenticationError("Token missing sub claim")
    return clerk_id