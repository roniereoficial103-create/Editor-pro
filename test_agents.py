import unittest
from agents import AGENTS, EditingJob, run

class AgentTests(unittest.IsolatedAsyncioTestCase):
    async def test_dependencies(self):
        completed=set()
        def executor(name):
            async def execute(context):
                self.assertEqual(set(context["dependencies"]),set(AGENTS[name][1]))
                self.assertTrue(set(AGENTS[name][1])<=completed)
                completed.add(name)
                return {"approved":False,"test":name}
            return execute
        job=EditingJob(["fixture.mp4"])
        result=await run(job,{name:executor(name) for name in AGENTS})
        self.assertEqual(completed,set(AGENTS))
        self.assertFalse(result["approved"])
        self.assertTrue(all(s=="completed" for s in job.status.values()))

    async def test_missing_executor(self):
        with self.assertRaises(RuntimeError):
            await run(EditingJob(["fixture.mp4"]),{})

    async def test_failure(self):
        async def fail(context):
            raise ValueError("fixture failure")
        job=EditingJob(["fixture.mp4"])
        with self.assertRaises(ValueError):
            await run(job,{name:fail for name in AGENTS})
        self.assertEqual(job.status["references"],"failed")
        self.assertEqual(job.status["director"],"pending")
