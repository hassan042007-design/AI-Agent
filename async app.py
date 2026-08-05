# [1] without async/await
import time

def wait1():
    print("wait 1")
    time.sleep(5)
    print("done")


def wait2():
    print("wait 2")
    time.sleep(5)
    print("done")

# wait1()
# wait2()



# [2] with async/await
import asyncio

async def wait3():
    print("wait 3")
    await asyncio.sleep(5)
    print("done3")

async def wait4():
    print("wait 4")
    await asyncio.sleep(5)
    print("done4")

async def main():

    await   asyncio.gather(wait3(), wait4())


asyncio.run(main())