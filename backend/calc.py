#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import re
from collections import namedtuple

__author__ = 'mejty'

from flask import Flask, jsonify, request
from flask_cors import cross_origin

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


class OsProperties(namedtuple('OsProperties', 'id, name, icon, price_coefficient')):
    def response_dict(self):
        return {'id': self.id, 'name': self.name, 'icon': self.icon}


SUPPORTED_OS = [
    OsProperties(id=0, name='Debian 9', price_coefficient=0, icon="https://www.debian.org/logos/openlogo-nd.svg"),
    OsProperties(id=1, name='CentOS 7', price_coefficient=0, icon="https://upload.wikimedia.org/wikipedia/commons/9/9e/CentOS_Graphical_Symbol.svg"),
    OsProperties(id=2, name='Windows Server 2016', price_coefficient=0.89, icon="https://upload.wikimedia.org/wikipedia/commons/3/3e/Windows_logo_%E2%80%93_2012_%28blue-purple%29.svg"),
                ]


def bounded_int(value, low, high):
    # Vue range controls can send numeric strings.
    if isinstance(value, str) and re.fullmatch(r"[0-9]{1,3}", value):
        value = int(value)
    if type(value) is not int or not low <= value <= high:
        raise ValueError
    return value


@app.route('/price', methods=('POST', ))
@cross_origin()
def calc_server_price():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("os"), dict):
        return jsonify(error="Expected a server configuration and OS"), 400

    try:
        cpu = bounded_int(data.get("cpu_count"), 1, 16)
        memory = bounded_int(data.get("memory_size"), 1, 64)
        disk = bounded_int(data.get("disk_size"), 10, 750)
        os_id = bounded_int(data["os"].get("id"), 0, len(SUPPORTED_OS) - 1)
    except ValueError:
        return jsonify(error="Invalid CPU, memory, disk size or OS ID"), 400

    for option in ("secure_cloud", "disaster_recovery"):
        if not isinstance(data.get(option, False), bool):
            return jsonify(error=f"{option} must be a boolean"), 400

    base = cpu * 123 + memory * 478 + disk * 30
    price = base + base * SUPPORTED_OS[os_id].price_coefficient
    if data.get("secure_cloud"):
        price += base * 0.21
    if data.get("disaster_recovery"):
        price += base * 0.72
    return jsonify(price=round(price))


@app.route('/os', methods=('GET', ))
@cross_origin()
def supported_os():
    return jsonify([i.response_dict() for i in SUPPORTED_OS])
