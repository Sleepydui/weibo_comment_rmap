import os
import preprocess
import semantics
import relation_no
import addSemantic
import addWords
import data2tree
import downloadImg
import build_data_structure


filename = '11229'

fake_data = True

if fake_data:
  build_data_structure.go(filename)




preprocess.process(filename) # data中有新数据再进行
print('sentiment analysis')
semantics.process(filename) # 同上
# 新浪接口问题，都处理为没有关注
print('following relation')
# relation.process(filename)
relation_no.process(filename)
print('opinion')
addSemantic.process(filename)
print('keywords')
addWords.process(filename)
data2tree.process(filename)
# downloadImg.process(filename)