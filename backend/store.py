# -*- coding: utf-8 -*-
"""内存数据存储与幂等造数（硬约束：造数幂等）。"""
from datetime import datetime

# 城市差标基线（元/天）
CITY_LIMIT = {"北京": 800, "上海": 800, "深圳": 600}


def daily_limit(city):
    return CITY_LIMIT.get(city, 500)


class Store(object):
    def __init__(self):
        self.applications = {}
        self.bookings = {}
        self.invoices = {}
        self._seq = 0

    def seed(self):
        """幂等造数：清空重建。"""
        self.applications = {}
        self.bookings = {}
        self.invoices = {}
        self._seq = 0

    def next_id(self, prefix):
        self._seq += 1
        return "{}{:04d}".format(prefix, self._seq)


store = Store()
