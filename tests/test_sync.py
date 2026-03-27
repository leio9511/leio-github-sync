import os
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'scripts'))
import sync

class TestSyncUnit(unittest.TestCase):

    def test_get_repo_name(self):
        self.assertEqual(sync.get_repo_name("/root/projects/leio-github-sync"), "leio-github-sync")
        self.assertEqual(sync.get_repo_name("/root/projects/my-app/"), "my-app")
        self.assertEqual(sync.get_repo_name("my-app"), "my-app")
        self.assertEqual(sync.get_repo_name("."), os.path.basename(os.path.abspath(".")))

    @patch('sync.run_command')
    @patch('sync.os.path.exists', return_value=True)
    def test_sync_fails_if_not_git_repo(self, mock_exists, mock_run):
        # mock git rev-parse returning failure
        mock_result = MagicMock()
        mock_result.returncode = 128
        mock_result.stdout = ""
        mock_run.return_value = mock_result

        with self.assertRaises(SystemExit) as cm:
            sync.sync_project("/fake/dir")
        self.assertEqual(cm.exception.code, 1)

    @patch('sync.run_command')
    @patch('sync.os.path.exists', return_value=True)
    def test_sync_fails_if_not_authenticated(self, mock_exists, mock_run):
        def side_effect(cmd, **kwargs):
            res = MagicMock()
            if "rev-parse" in cmd:
                res.returncode = 0
                res.stdout = "true\n"
            elif "auth" in cmd:
                res.returncode = 1
                res.stderr = "not logged in"
            return res
        mock_run.side_effect = side_effect

        with self.assertRaises(SystemExit) as cm:
            sync.sync_project("/fake/dir")
        self.assertEqual(cm.exception.code, 1)

    @patch('sync.run_command')
    @patch('sync.os.path.exists', return_value=True)
    @patch('sync.print')
    def test_sync_creates_repo_and_pushes(self, mock_print, mock_exists, mock_run):
        def side_effect(cmd, **kwargs):
            res = MagicMock()
            res.returncode = 0
            res.stdout = ""
            res.stderr = ""
            
            if "rev-parse" in cmd:
                res.stdout = "true\n"
            elif "auth" in cmd:
                pass
            elif "remote" in cmd and "get-url" in cmd:
                res.returncode = 1 # no origin
            elif "repo" in cmd and "view" in cmd:
                res.returncode = 1 # doesn't exist on github
            elif "repo" in cmd and "create" in cmd:
                pass # success
            elif "branch" in cmd:
                res.stdout = "master"
            elif "push" in cmd:
                pass # success
                
            return res
            
        mock_run.side_effect = side_effect
        
        sync.sync_project("/fake/my-new-repo")
        
        # Check that run_command was called with create
        create_called = False
        push_called = False
        for call in mock_run.call_args_list:
            cmd = call[0][0]
            if cmd[:3] == ["gh", "repo", "create"]:
                create_called = True
                self.assertEqual(cmd[3], "my-new-repo")
                self.assertIn("--public", cmd)
                self.assertIn("--source=.", cmd)
                self.assertIn("--remote=origin", cmd)
            elif cmd[:2] == ["git", "push"] and "-u" in cmd:
                push_called = True
                self.assertEqual(cmd[-2:], ["origin", "master"])
                
        self.assertTrue(create_called)
        self.assertTrue(push_called)
        mock_print.assert_any_call("Repository Created.")

    @patch('sync.run_command')
    @patch('sync.os.path.exists', return_value=True)
    @patch('sync.print')
    def test_sync_updates_existing_repo(self, mock_print, mock_exists, mock_run):
        def side_effect(cmd, **kwargs):
            res = MagicMock()
            res.returncode = 0
            res.stdout = ""
            res.stderr = ""
            
            if "rev-parse" in cmd:
                res.stdout = "true\n"
            elif "auth" in cmd:
                pass
            elif "remote" in cmd and "get-url" in cmd:
                res.returncode = 0 # origin exists
            elif "branch" in cmd:
                res.stdout = "main"
            elif "push" in cmd:
                pass # success
                
            return res
            
        mock_run.side_effect = side_effect
        
        sync.sync_project("/fake/existing-repo")
        
        create_called = False
        push_called = False
        for call in mock_run.call_args_list:
            cmd = call[0][0]
            if "create" in cmd:
                create_called = True
            elif cmd[:2] == ["git", "push"] and "-u" in cmd:
                push_called = True
                self.assertEqual(cmd[-2:], ["origin", "main"])
                
        self.assertFalse(create_called)
        self.assertTrue(push_called)
        mock_print.assert_any_call("Repository Updated.")

if __name__ == '__main__':
    unittest.main()