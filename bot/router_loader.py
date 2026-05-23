# bot/router_loader.py

import importlib
import pkgutil
import os
from aiogram import Router

def load_routers() -> Router:
    main_router = Router()
    routers_dir = "routers"

    print("📦 Memulai load router...")

    for _, module_name, ispkg in pkgutil.iter_modules([routers_dir]):
        if ispkg:
            handler_path = os.path.join(routers_dir, module_name, "handler.py")
            if os.path.isfile(handler_path):
                try:
                    mod = importlib.import_module(f"routers.{module_name}.handler")
                    if hasattr(mod, "router"):
                        print(f"✅ Router dari {module_name} dimuat")
                        main_router.include_router(mod.router)
                    else:
                        print(f"⚠️ Tidak ada objek 'router' di {module_name}/handler.py")
                except Exception as e:
                    print(f"❌ Gagal memuat router dari {module_name}: {e}")
            else:
                print(f"⏩ Lewati {module_name} (tidak ada handler.py)")
        else:
            # Optional: skip file py langsung di routers/
            pass

    return main_router
