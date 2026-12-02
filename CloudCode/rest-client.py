#!/usr/bin/env python3
import requests
import json
import sys


# send http request and receive new group code with a prompt
def create(addr, debug=False):
    headers = {'content-type': 'application/json'}
    create_url = addr + "/api/create"

    response = requests.post(create_url, headers=headers)
    response = json.loads(response.text)
    print("Response is", response)

    groupCode=response["groupCode"]
    prompt=response["prompt"]
    print("groupCode is", groupCode)
    print("prompt is", prompt)



# send http request with a group code and receive the associated prompt
def join(addr, debug=False):
    headers = {'content-type': 'application/json'}
    join_url = addr + "/api/join"

    # join() args = group code 
    args = { "groupCode" : groupCode}
    args = json.dumps(args, separators=(',', ':'))

    response = requests.post(join_url, data=args, headers=headers)
    response = json.loads(response.text)
    print("Response is", response)

    groupCode_=response["groupCode"]
    prompt=response["prompt"]
    print("groupCode is", groupCode_)
    print("prompt is", prompt)


# send http request with a group code, prompt, and answer to receive the similarity result
def answer(addr, debug=False):
    headers = {'content-type': 'application/json'}
    answer_url = addr + "/api/answer"

    # answer() args = group code ,answer
    args = { "groupCode" : groupCode , "answer":sent}
    args = json.dumps(args, separators=(',', ':'))

    response = requests.post(answer_url, data=args, headers=headers)
    response = json.loads(response.text)
    print("Response is", response)

    groupCode_=response["groupCode"]
    result =response["result"]
    print("groupCode is", groupCode_)
    print("result is", result)


# send http request with a group code and prompt to receive the updated similarity result
def update(addr, debug=False):
    headers = {'content-type': 'application/json'}
    update_url = addr + "/api/update"

    # update() args = group code 
    args = { "groupCode" : groupCode }
    args = json.dumps(args, separators=(',', ':'))

    response = requests.post(update_url, data=args, headers=headers)
    response = json.loads(response.text)
    print("Response is", response)

    groupCode_=response["groupCode"]
    result =response["result"]
    print("groupCode is", groupCode_)
    print("result is", result)


# send http request with a sentence and receive similarity result
def telepathyGame(addr, debug=False):
    headers = {'content-type': 'application/json'}
    game_url = addr + "/api/telepathygame"

    sentences = ["Beautiful", "I love it!", "Colorful", "It's cute" , "Bright", "I hate this"]

    sentences = jsonpickle.encode(sentences)
    args = json.dumps(sentences, separators=(',', ':'))
    response = requests.post(game_url, data=args, headers=headers)
    #if debug:
        # decode response
    
    response = json.loads(response.text)
    print("Response is", response)



#host = "localhost"
host = "162.222.177.246"
addr = f"http://{host}:5001"
print(f"Running telepathyGame on {addr}")


cmd = str(sys.argv[1])
groupCode = int(sys.argv[2])
sent= str(sys.argv[3])

print("cmd ", cmd, " groupCode ", groupCode , " answer ", sent)
# create 0 0
# join 1234 0
# answer 1234 Beautiful
# answer 1234 Bright


if cmd == 'create':
    create(addr, debug=True)

elif cmd == 'join':
    join(addr, debug=True)

elif cmd == 'answer':
    answer(addr, debug=True)

elif cmd == 'update':
    update(addr, debug=True)

#telepathyGame(addr, debug=True)
