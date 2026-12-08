# -*- coding: utf-8 -*-
"""Settings 单例：统一从环境变量/.env 读取，禁止硬编码。"""
import os

from dotenv import load_dotenv

load_dotenv()


class Settings(object):
    BASE_URL = os.environ.get("BASE_URL", "")
    API_TOKEN = os.environ.get("API_TOKEN", "")
    UI_BASE_URL = os.environ.get("UI_BASE_URL", "")
    # 数据互通：C 端资源代理上游（interop-v0.1，禁止硬编码）
    TRAVEL_APP_BASE_URL = os.environ.get("TRAVEL_APP_BASE_URL", "")
    TRAVEL_APP_TOKEN = os.environ.get("TRAVEL_APP_TOKEN", "")

    @property
    def ready(self):
        return bool(self.BASE_URL and self.API_TOKEN)

    @property
    def ui_ready(self):
        return bool(self.UI_BASE_URL)

    @property
    def interop_ready(self):
        """互通配置齐全才允许上游探测，否则互通用例 skip。"""
        return bool(self.TRAVEL_APP_BASE_URL and self.TRAVEL_APP_TOKEN)


settings = Settings()
