#!/usr/bin/env python3

from flask import Flask, request, Response, render_template
import random
import torch
import redis
import json

redisClient = redis.StrictRedis(host= "localhost", port=6379, db=0,  charset="utf-8", decode_responses=True)
#random_prompts=["The best weather is ..", "Think of a color", "The biggest news right now is .." , "Think of a Music genre", "Think of an animal"]
redisClient.sadd("random_prompts", "The best weather is ..", "Think of a color", "The biggest news right now is .." , "Think of a Music genre", "Think of an animal")
# retrieve a random prompt from redis redisClient.srandmember(random_prompts, 1)

# Initialize the Flask application
app = Flask(__name__)

import logging
log = logging.getLogger('werkzeug')
log.setLevel(logging.DEBUG)

#import SentenceTransformer model and CosineSimilarity function 
from sentence_transformers import SentenceTransformer
model = SentenceTransformer('sentence-transformers/paraphrase-MiniLM-L6-v2')
cos = torch.nn.CosineSimilarity(dim=0, eps=1e-6)

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/create', methods=['POST'])
def create():
#random group code
#check storage 
    #if match exist create new group code
    #else return new code with a prompt
    
    prompt = redisClient.srandmember("random_prompts")
    groupCode = 0

    while(True):
        groupCode = int(random.random() *10000)
        if (groupCode <1000):
            continue
        if (redisClient.exists(groupCode)  == 0):
            redisClient.set(groupCode, prompt)
            break

    print("groupCode ", groupCode)
    print("prompt ", prompt)
    response = {"groupCode":groupCode, "prompt":prompt}
    response = json.dumps(response, separators=(',', ':'))
    return Response(response=response, status=200, mimetype="application/json")

@app.route('/api/join', methods=['POST'])
def join():
    r = request
    args = json.loads(r.data)
    groupCode = args['groupCode']
    print("groupCode ", groupCode)
    prompt = "No prompt!"

    if (redisClient.exists(groupCode) == 0):
        prompt = "This group code doesn't exist!"
    else:
        prompt = redisClient.get(groupCode)
    print("prompt ", prompt)
    response = {"groupCode":groupCode, "prompt":prompt}
    response = json.dumps(response, separators=(',', ':'))
    return Response(response=response, status=200, mimetype="application/json")

@app.route('/api/answer', methods=['POST'])
def answer():
    r = request
    args = json.loads(r.data)
    groupCode = args['groupCode']
    answer = args['answer']
    print("groupCode ", groupCode)
    print("answer ", answer)
    key = str(groupCode) + "-answers"
    prompt = redisClient.get(groupCode)
    print("prompt ", prompt)
    newAnswerAdded = True
    result = 0

    if (redisClient.exists(groupCode) == 0):
        result = "This group code doesn't exist!"
        newAnswerAdded = False
    elif ((redisClient.sadd(key, answer)) == 0):
        # only enters this if statement when adding the answer fails 
        # thten loop until it is added successfully
        # if return value is 1 the answer was added successfully
        # if return value is 0 
        newAnswerAdded = True
        # while answer is not added 
        # add space to the end, it doesn't affect the embedding 
        while(redisClient.sadd(key, answer) == 0):
            answer =answer+" " 

    #if there are 2 or more answers call telepathygame 
    if (len(redisClient.smembers(key) ) > 1):
        redis_answers = redisClient.smembers(key)
        answers = []
        for ans in redis_answers:
            answers.append(ans)
        result = round(( 100 * telepathygame(answers)), 2)
            
        key = str(groupCode) + "-result"
        redisClient.set(key, result)
        result = str(result) + "%"

    elif (newAnswerAdded):
        result = "Waiting for your freinds' answers"

    response = {"groupCode":groupCode, "prompt":prompt, "result":result}
    response = json.dumps(response, separators=(',', ':'))
    return Response(response=response, status=200, mimetype="application/json")


@app.route('/api/update', methods=['POST'])
def update():
    r = request
    args = json.loads(r.data)
    groupCode = args['groupCode']
    print("groupCode ", groupCode)
    key = str(groupCode) + "-result"
    result = 0
    prompt = redisClient.get(groupCode)
    print("prompt ", prompt)

    if (redisClient.exists(groupCode) == 0):
        result = "This group code doesn't exist!"
    elif (redisClient.exists(key) == 0):
        result = "Waiting for your freinds' answers"
    else:
        result = redisClient.get(key)
        result = str(result) + "%"

    response = {"groupCode":groupCode,  "prompt":prompt, "result":result}
    response = json.dumps(response, separators=(',', ':'))
    return Response(response=response, status=200, mimetype="application/json")


@app.route('/api/telepathygame', methods=['POST'])
def telepathygame(sentences):
    length = len(sentences)
    
    embeddings = model.encode(sentences, convert_to_tensor=True)
    total = similarity( embeddings, 0)

    print("total ", total)
    print("denominator ", length)
    result = float(total)/length
    print("output ", result)

    # if there are 2 answers the recursion won't work in similarity  
    if length == 2:
        result = min(1, result*2)
        print("Adjusted result ", result)
    # add 30% boost to the result
    else: 
        print("Adjusted result ", max(result, result*1.3))
        result = max( result, result*1.3)
        print("Adjusted result ", min(1, result*1.3))
        result =  min(1, result*1.3)

    return result

# recursive function
def similarity( words, total):
  print("length ", len(words))
  if len(words) == 1:
    return total

  else:
    length = len(words)
    word0 = words[length-1]
    words = words[0:length-1]
    print("word0 ", word0)

    for word in words:
      total += cos(word0, word)
  

  return total


# start flask app
app.run(host="0.0.0.0", port=5001)
