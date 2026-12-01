"""
Copyright (c) 2015 Michael Bright and Bamboo HR LLC

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""
from mock.mock import MagicMock

from rapid.ci.vcs.github_controller import GithubController
from tests.framework.unit_test import UnitTest


class TestGithubController(UnitTest):

    def test_load_default_parameters_limits_length(self):
        config = MagicMock()
        config.github_default_parameters = "commit_message:head_commit.message[5]\ncommit:head_commit.id"
        controller = GithubController(MagicMock(), config, MagicMock())
        payload = {"head_commit": {"message": "abcdefghij", "id": "abc123"}}

        parameters = controller._load_default_parameters(payload)

        self.assertEqual("abcde", parameters["commit_message"])
        self.assertEqual("abc123", parameters["commit"])

    def test_load_default_parameters_keeps_short_value(self):
        config = MagicMock()
        config.github_default_parameters = "commit_message:head_commit.message[50]"
        controller = GithubController(MagicMock(), config, MagicMock())

        parameters = controller._load_default_parameters({"head_commit": {"message": "Fix the list"}})

        self.assertEqual("Fix the list", parameters["commit_message"])

    def test_load_default_parameters_ignores_non_numeric_suffix(self):
        config = MagicMock()
        config.github_default_parameters = "commit_message:head_commit.message[abc]"
        controller = GithubController(MagicMock(), config, MagicMock())

        parameters = controller._load_default_parameters({"head_commit": {"message": "Fix the list"}})

        self.assertNotIn("commit_message", parameters)

    def test_load_default_parameters_allows_zero_length(self):
        config = MagicMock()
        config.github_default_parameters = "commit_message:head_commit.message[0]\ncommit:head_commit.id"
        controller = GithubController(MagicMock(), config, MagicMock())

        parameters = controller._load_default_parameters({"head_commit": {"message": "abcdefghij", "id": "abc123"}})

        self.assertNotIn("commit_message", parameters)
        self.assertEqual("abc123", parameters["commit"])

    def test_load_default_parameters_leaves_non_strings(self):
        config = MagicMock()
        config.github_default_parameters = "additions:stats.additions[2]\nfiles:head_commit.files[2]"
        controller = GithubController(MagicMock(), config, MagicMock())
        files = [{"filename": "a.py"}]

        parameters = controller._load_default_parameters({"stats": {"additions": 12345}, "head_commit": {"files": files}})

        self.assertEqual(12345, parameters["additions"])
        self.assertIs(files, parameters["files"])

    def test_load_default_parameters_caps_at_4000_characters(self):
        config = MagicMock()
        config.github_default_parameters = "commit_message:head_commit.message[5000]\nbody:head_commit.body"
        controller = GithubController(MagicMock(), config, MagicMock())

        parameters = controller._load_default_parameters({"head_commit": {"message": "a" * 4000, "body": "b" * 4000}})

        self.assertEqual("a" * 4000, parameters["commit_message"])
        self.assertEqual("b" * 4000, parameters["body"])

    def test_load_default_parameters_skips_when_unset(self):
        config = MagicMock()
        config.github_default_parameters = None
        controller = GithubController(MagicMock(), config, MagicMock())

        parameters = controller._load_default_parameters({"head_commit": {"message": "Fix the list"}})

        self.assertEqual({}, parameters)

    def test_get_json_value(self):
        mock_config = MagicMock()
        controller = GithubController(MagicMock(), MagicMock(), mock_config)

        self.assertEqual('something', controller._get_json_value({'test': {'trial': {'value': 'something'}}}, 'test.trial.value'))

    def test_process_webhooks_wraps_properly(self):
        controller = GithubController(MagicMock(), MagicMock(), MagicMock())

        self.assertEqual('wrapped_json_response', controller.process_webhooks.__func__.__name__)

    def test_process_webhooks_pipeline_wraps_properly(self):
        controller = GithubController(MagicMock(), MagicMock(), MagicMock())

        self.assertEqual('wrapped_json_response', controller.process_webhooks_pipeline.__func__.__name__)
