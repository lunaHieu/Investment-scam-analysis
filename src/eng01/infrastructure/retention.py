"""Bounded retention worker. Uses maintenance credentials, never runtime/admin."""
import argparse
import json
import time
from sqlalchemy import text
from eng01.infrastructure.config import settings_for
from eng01.infrastructure.postgres import make_engine


def sweep(engine,batch_size=100):
    if type(batch_size) is not int or not 1<=batch_size<=1000:raise ValueError('Batch size must be 1..1000')
    with engine.begin() as c:
        result = c.execute(text('SELECT eng01_purge_expired(:size)'), {'size': batch_size}).scalar_one()
        if c.execute(text("SELECT to_regprocedure('public.eng01_backend_purge(integer)') IS NOT NULL")).scalar_one():
            result.update(c.execute(text('SELECT eng01_backend_purge(:size)'),{'size':batch_size}).scalar_one())
        if c.execute(text("SELECT to_regprocedure('public.eng01_core_purge_expired(integer)') IS NOT NULL")).scalar_one():
            result["core_sessions_deleted"] = c.execute(
                text("SELECT public.eng01_core_purge_expired(:size)"), {"size": batch_size}).scalar_one()
        return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--once',action='store_true')
    parser.add_argument('--interval',type=float,default=5)
    args=parser.parse_args()
    if not 1<=args.interval<=30:parser.error('interval must be 1..30 seconds')
    engine=make_engine(settings_for('maintenance'))
    try:
        while True:
            try:
                result=sweep(engine)
                if args.once or any(result.values()):print(json.dumps(result),flush=True)
            except Exception:
                print(json.dumps({'status':'RETENTION_UNAVAILABLE'}),flush=True)
                if args.once:raise SystemExit(1) from None
            if args.once:break
            time.sleep(args.interval)
    finally:engine.dispose()


if __name__=='__main__':main()
