#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
from collections import namedtuple

__author__ = 'mejty'

from flask import Flask, jsonify
from flask import request
from flask_cors import cross_origin

app = Flask(__name__)


class OsProperties(namedtuple('OsProperties', 'id, name, icon, price_coefficient')):
    def response_dict(self):
        return {'id': self.id, 'name': self.name, 'icon': self.icon}


SUPPORTED_OS = [
    OsProperties(id=0, name='Debian 9', price_coefficient=0, icon="https://www.debian.org/logos/openlogo-nd.svg"),
    OsProperties(id=1, name='CentOS 7', price_coefficient=0, icon="https://upload.wikimedia.org/wikipedia/commons/9/9e/CentOS_Graphical_Symbol.svg"),
    OsProperties(id=2, name='Windows Server 2016', price_coefficient=0.89, icon="https://upload.wikimedia.org/wikipedia/commons/3/3e/Windows_logo_%E2%80%93_2012_%28blue-purple%29.svg"),
                ]


@app.route('/price', methods=('POST', ))
@cross_origin()
def calc_server_price():
    REQUIRED_SERVER_PARAMS = {'cpu_count', 'memory_size', 'disk_size', 'os'}
    data = request.json
    price = 0
    try:
        if REQUIRED_SERVER_PARAMS <= set(data):
            price += int(data['cpu_count']) * 123
            price += int(data['memory_size']) * 478
            price += int(data['disk_size']) * 30
            os_id = data['os'].get('id', 0)
            if len(SUPPORTED_OS) < os_id:
                return 'bad request! This os is not supported: id: {os_id}'.format(os_id=os_id), 400
            os_price = price * SUPPORTED_OS[os_id].price_coefficient
            secure_cloud_price = price * 0.21 if data.get('secure_cloud', False) else 0
            disaster_recovery_price = price * 0.72 if data.get('disaster_recovery', False) else 0
            price += os_price
            price += secure_cloud_price
            price += disaster_recovery_price
            return jsonify(price=round(price))
    except Exception:
        pass
    return 'bad request! This prams are required: {params}'.format(params=", ".join(REQUIRED_SERVER_PARAMS - set(data))), 400


@app.route('/os', methods=('GET', ))
@cross_origin()
def supported_os():
    return jsonify([i.response_dict() for i in SUPPORTED_OS])
