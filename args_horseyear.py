import argparse
blessings=['新年快乐','越人先越己，赶路须定心']
def configsparse(blessinglist:list):
    parser=argparse.ArgumentParser(description="new year's blessings")
    for i in range(len(blessinglist)):
        parser.add_argument(f'blessing_{i}',help=f"one's blessing {i}")
    args=parser.parse_args(blessinglist)
    return args
argpokl=configsparse(blessings)
