# -*- coding: utf-8 -*-
"""Settings 单例：统一从环境变量/.env 读取，禁止硬编码。"""
import os

from dotenv import load_dotenv

load_dotenv()


class Settings(object):
    BASE_URL = os.environ.get("BASE_URL", "")
    API_TOKEN = os.environ.get("API_TOKEN", "")
    UI_BASE_URL = os.environ.get("UI_BASE_URL", "")

    @property
    def ready(self):
        return bool(self.BASE_URL and self.API_TOKEN)

    @property
    def ui_ready(self):
        return bool(self.UI_BASE_URL)


settings = Settings()
