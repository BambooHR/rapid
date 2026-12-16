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
from mock.mock import Mock

from rapid.ci.data.commit_dal import CommitDal
from rapid.ci.data.models import Commit, PipelineInstanceCommit
from tests.framework.unit_test import UnitTest


class TestCommitDal(UnitTest):

    def _added(self, session, model):
        return [call.args[0] for call in session.add.call_args_list if isinstance(call.args[0], model)]

    def test_create_git_commit_reuses_existing_commit(self):
        session = Mock()
        session.query.return_value.filter.return_value.first.return_value = Mock(id=971827)

        CommitDal().create_git_commit('c' * 40, 1, pipeline_instance_id=99, in_session=session)

        self.assertEqual([], self._added(session, Commit))
        links = self._added(session, PipelineInstanceCommit)
        self.assertEqual([(99, 971827)], [(link.pipeline_instance_id, link.commit_id) for link in links])
        session.commit.assert_not_called()

    def test_create_git_commit_creates_missing_commit(self):
        session = Mock()
        session.query.return_value.filter.return_value.first.return_value = None

        CommitDal().create_git_commit('d' * 40, 1, pipeline_instance_id=99, in_session=session)

        commits = self._added(session, Commit)
        self.assertEqual([('d' * 40, 1)], [(commit.commit_identifier, commit.vcs_id) for commit in commits])
        self.assertEqual(1, len(self._added(session, PipelineInstanceCommit)))
