# -*- coding: utf-8 -*-
# @Author: wakouboy
# @Date:   2021-12-14 11:11:08
# @Last Modified by:   wakouboy
# @Last Modified time: 2021-12-14 11:29:51
import os
import json
fields = ['original_text', 'text', 't', 'username', 'city', 'province',
            'gender', 'verified', 'verified_type', 'verified_reason', 'user_description', 'friends_count',
            'statuses_count', 'followers_count', 'uid', 'mid', 'parent', 'reposts_count', 'direct_reposts_count']


def go(filename):
  inpt_file = open('data' + '/' + filename + '.json', 'r', encoding="utf8")
  inpt = json.load(inpt_file)
  inpt_file.close()


  data = []

  for item in inpt:
    n = [ '' for i in range(len(fields))]

    for i in range(len(fields)):
      if fields[i] == 'original_text':
        n[i] = item['text']
      if fields[i] == 'text':
        n[i] = item['text'].split('//@')[0]
      if fields[i] == 't':
        n[i] = item['time']
      if fields[i] == 'uid':
        n[i] = item['uid']
      if fields[i] == 'mid':
        n[i] = item['mid']
      if fields[i] == 'username':
        n[i] = item['name']
      if fields[i] == 'parent':
        n[i] = item.get('pid', '')
      if fields[i] == 'reposts_count':
        n[i] = item.get('reposts_count', 0)
    data.append(n)

  outputFileName = "data/" + filename + '.json'
  outputFile = open(outputFileName, "w")
  json.dump({'fields': fields, 'data': data},
                        outputFile, ensure_ascii=False)
  outputFile.close()


