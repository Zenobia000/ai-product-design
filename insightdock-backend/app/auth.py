"""權限服務：研究員／團隊／客戶三種角色。

- 開發時（AUTH_DISABLED=true）：用 X-Dev-Role 標頭切換角色，不用登入。
- 正式版：前端用 Supabase 登入後，把 access token 放在 Authorization: Bearer <token>，
  後端用 SUPABASE_JWT_SECRET 驗證，角色放在使用者的 app_metadata.role。
  資料庫那邊再用 RLS 擋一次（見 supabase/schema.sql），前後端兩道防線。
"""
from typing import Optional

from fastapi import Depends, Header, HTTPException

from .config import settings
from .schemas import User


def get_current_user(
    authorization: Optional[str] = Header(None),
    x_dev_role: Optional[str] = Header(None),
) -> User:
    if settings.AUTH_DISABLED:
        role = x_dev_role or "researcher"
        if role not in ("researcher", "team", "client"):
            raise HTTPException(400, "X-Dev-Role 只能是 researcher、team、client")
        return User(id=f"dev-{role}", role=role)

    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "請先登入")
    import jwt  # PyJWT
    try:
        claims = jwt.decode(authorization[7:], settings.SUPABASE_JWT_SECRET,
                            algorithms=["HS256"], audience="authenticated")
    except jwt.PyJWTError:
        raise HTTPException(401, "登入已失效，請重新登入")
    role = (claims.get("app_metadata") or {}).get("role", "client")  # 沒設定角色的當客戶，權限最小
    return User(id=claims["sub"], role=role)


def require_roles(*roles: str):
    """用法：user: User = Depends(require_roles("researcher"))"""
    def checker(user: User = Depends(get_current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(403, "你的角色沒有權限使用這個功能")
        return user
    return checker
