```
cms_service/
├── app/
│   ├── main.py
│   ├── core/
│   │   ├── config.py          # settings, env, constants
│   │   ├── security.py        # JWT, password hashing
│   │   └── logging.py         # logging config (optional)
│   ├── db/
│   │   ├── base.py            # Base metadata / SQLModel base
│   │   ├── session.py         # engine, SessionLocal / async session
│   │   └── init_db.py         # initial data, e.g. admin user
│   ├── models/
│   │   ├── user.py
│   │   ├── post.py
│   │   ├── tag.py
│   │   ├── media.py
│   │   └── activity_log.py
│   ├── schemas/
│   │   ├── user.py
│   │   ├── post.py
│   │   ├── tag.py
│   │   ├── media.py
│   │   └── activity_log.py
│   ├── routers/
│   │   ├── user_router.py
│   │   ├── post_router.py
│   │   ├── tags_router.py
│   │   ├── media_router.py
│   │   ├── auth_router.py
│   │   └── activity_log_router.py   
│   ├── api/
│   │   ├── deps.py            # common dependencies (DB session, auth)
│   │   └── v1/
│   │       ├── posts.py       # /posts, /public/posts
│   │       ├── tags.py        # /tags/primary, /tags/secondary
│   │       ├── media.py       # /media/upload
│   │       ├── auth.py        # /auth/login, /auth/refresh
│   │       └── activity.py    # (optional) logs listing for admin
│   ├── services/
│   │   ├── storage/
│   │   │   ├── base.py        # StorageProvider interface
│   │   │   ├── supabase.py    # Supabase implementation
│   │   │   └── s3.py          # S3 implementation (later)
│   │   ├── post_service.py    # publish/unpublish/archive logic
│   │   └── auth_service.py    # JWT creation, user auth helpers
│   ├── utils/
│   │   ├── markdown.py        # read_time calc, md helpers
│   │   └── time.py            # timezone helpers, now()
│   └── __init__.py
├── alembic/                   # migrations (if using Alembic)
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
├── tests/
│   ├── __init__.py
│   ├── test_posts.py
│   ├── test_tags.py
│   └── test_auth.py
├── pyproject.toml / setup.cfg / requirements.txt
├── .env.example
├── .env                       # (gitignored)
├── .gitignore
└── README.md

```