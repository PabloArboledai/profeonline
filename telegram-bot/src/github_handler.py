"""
GitHub Handler module for the Telegram Bot.
Handles communication with GitHub API for repository operations.
"""
import logging
from typing import List, Dict, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class Issue:
    """Represents a GitHub issue."""
    number: int
    title: str
    state: str
    url: str
    author: str
    created_at: str
    labels: List[str]


@dataclass
class PullRequest:
    """Represents a GitHub pull request."""
    number: int
    title: str
    state: str
    url: str
    author: str
    created_at: str
    head_branch: str
    base_branch: str


@dataclass
class Commit:
    """Represents a GitHub commit."""
    sha: str
    message: str
    author: str
    date: str
    url: str


class GitHubHandler:
    """Handles GitHub API operations."""
    
    def __init__(self, token: str, repo: str):
        """
        Initialize GitHub handler.
        
        Args:
            token: GitHub Personal Access Token
            repo: Repository in format "owner/repo"
        """
        self.token = token
        self.repo = repo
        self._github = None
        self._repo_obj = None
    
    def _get_repo(self):
        """Lazy initialization of GitHub client and repo."""
        if self._github is None:
            try:
                from github import Github
                self._github = Github(self.token)
                self._repo_obj = self._github.get_repo(self.repo)
            except ImportError:
                raise ImportError("PyGithub package not installed. Run: pip install PyGithub")
        return self._repo_obj
    
    def get_issues(self, state: str = "open", limit: int = 10) -> List[Issue]:
        """
        Get issues from the repository.
        
        Args:
            state: Issue state (open, closed, all)
            limit: Maximum number of issues to return
            
        Returns:
            List of Issue objects
        """
        try:
            repo = self._get_repo()
            issues = []
            
            for issue in repo.get_issues(state=state)[:limit]:
                # Skip pull requests (they appear as issues in GitHub API)
                if issue.pull_request:
                    continue
                    
                issues.append(Issue(
                    number=issue.number,
                    title=issue.title,
                    state=issue.state,
                    url=issue.html_url,
                    author=issue.user.login if issue.user else "Unknown",
                    created_at=issue.created_at.isoformat() if issue.created_at else "",
                    labels=[label.name for label in issue.labels]
                ))
            
            return issues
        except Exception as e:
            logger.error(f"Error fetching issues: {e}")
            return []
    
    def get_pull_requests(self, state: str = "open", limit: int = 10) -> List[PullRequest]:
        """
        Get pull requests from the repository.
        
        Args:
            state: PR state (open, closed, all)
            limit: Maximum number of PRs to return
            
        Returns:
            List of PullRequest objects
        """
        try:
            repo = self._get_repo()
            prs = []
            
            for pr in repo.get_pulls(state=state)[:limit]:
                prs.append(PullRequest(
                    number=pr.number,
                    title=pr.title,
                    state=pr.state,
                    url=pr.html_url,
                    author=pr.user.login if pr.user else "Unknown",
                    created_at=pr.created_at.isoformat() if pr.created_at else "",
                    head_branch=pr.head.ref,
                    base_branch=pr.base.ref
                ))
            
            return prs
        except Exception as e:
            logger.error(f"Error fetching pull requests: {e}")
            return []
    
    def get_commits(self, limit: int = 10) -> List[Commit]:
        """
        Get recent commits from the repository.
        
        Args:
            limit: Maximum number of commits to return
            
        Returns:
            List of Commit objects
        """
        try:
            repo = self._get_repo()
            commits = []
            
            for commit in repo.get_commits()[:limit]:
                commits.append(Commit(
                    sha=commit.sha[:7],
                    message=commit.commit.message.split("\n")[0][:100],
                    author=commit.commit.author.name if commit.commit.author else "Unknown",
                    date=commit.commit.author.date.isoformat() if commit.commit.author else "",
                    url=commit.html_url
                ))
            
            return commits
        except Exception as e:
            logger.error(f"Error fetching commits: {e}")
            return []
    
    def create_issue(self, title: str, body: str = "", labels: List[str] = None) -> Optional[Issue]:
        """
        Create a new issue in the repository.
        
        Args:
            title: Issue title
            body: Issue body/description
            labels: List of label names
            
        Returns:
            Created Issue object or None on failure
        """
        try:
            repo = self._get_repo()
            issue = repo.create_issue(
                title=title,
                body=body,
                labels=labels or []
            )
            
            return Issue(
                number=issue.number,
                title=issue.title,
                state=issue.state,
                url=issue.html_url,
                author=issue.user.login if issue.user else "Unknown",
                created_at=issue.created_at.isoformat() if issue.created_at else "",
                labels=[label.name for label in issue.labels]
            )
        except Exception as e:
            logger.error(f"Error creating issue: {e}")
            return None
    
    def get_issue(self, issue_number: int) -> Optional[Issue]:
        """
        Get a specific issue by number.
        
        Args:
            issue_number: Issue number
            
        Returns:
            Issue object or None if not found
        """
        try:
            repo = self._get_repo()
            issue = repo.get_issue(number=issue_number)
            
            return Issue(
                number=issue.number,
                title=issue.title,
                state=issue.state,
                url=issue.html_url,
                author=issue.user.login if issue.user else "Unknown",
                created_at=issue.created_at.isoformat() if issue.created_at else "",
                labels=[label.name for label in issue.labels]
            )
        except Exception as e:
            logger.error(f"Error fetching issue #{issue_number}: {e}")
            return None
    
    def get_issue_comments(self, issue_number: int, limit: int = 5) -> List[Dict]:
        """
        Get comments on a specific issue.
        
        Args:
            issue_number: Issue number
            limit: Maximum number of comments to return
            
        Returns:
            List of comment dictionaries
        """
        try:
            repo = self._get_repo()
            issue = repo.get_issue(number=issue_number)
            comments = []
            
            for comment in list(issue.get_comments())[-limit:]:
                comments.append({
                    "author": comment.user.login if comment.user else "Unknown",
                    "body": comment.body,
                    "created_at": comment.created_at.isoformat() if comment.created_at else "",
                    "url": comment.html_url
                })
            
            return comments
        except Exception as e:
            logger.error(f"Error fetching comments for issue #{issue_number}: {e}")
            return []
    
    def close_issue(self, issue_number: int, comment: str = None) -> bool:
        """
        Close a specific issue.
        
        Args:
            issue_number: Issue number
            comment: Optional comment to add before closing
            
        Returns:
            True if successful, False otherwise
        """
        try:
            repo = self._get_repo()
            issue = repo.get_issue(number=issue_number)
            
            if comment:
                issue.create_comment(comment)
            
            issue.edit(state="closed")
            logger.info(f"Issue #{issue_number} closed successfully")
            return True
        except Exception as e:
            logger.error(f"Error closing issue #{issue_number}: {e}")
            return False
    
    def add_comment_to_issue(self, issue_number: int, comment: str) -> bool:
        """
        Add a comment to a specific issue.
        
        Args:
            issue_number: Issue number
            comment: Comment text
            
        Returns:
            True if successful, False otherwise
        """
        try:
            repo = self._get_repo()
            issue = repo.get_issue(number=issue_number)
            issue.create_comment(comment)
            logger.info(f"Comment added to issue #{issue_number}")
            return True
        except Exception as e:
            logger.error(f"Error adding comment to issue #{issue_number}: {e}")
            return False
    
    def get_repo_info(self) -> Dict:
        """
        Get repository information.
        
        Returns:
            Dictionary with repository details
        """
        try:
            repo = self._get_repo()
            return {
                "name": repo.name,
                "full_name": repo.full_name,
                "description": repo.description or "Sin descripción",
                "url": repo.html_url,
                "stars": repo.stargazers_count,
                "forks": repo.forks_count,
                "open_issues": repo.open_issues_count,
                "default_branch": repo.default_branch,
                "language": repo.language or "No especificado",
                "created_at": repo.created_at.isoformat() if repo.created_at else "",
                "updated_at": repo.updated_at.isoformat() if repo.updated_at else ""
            }
        except Exception as e:
            logger.error(f"Error fetching repo info: {e}")
            return {}
    
    def format_issues_message(self, issues: List[Issue]) -> str:
        """Format issues list for Telegram message."""
        if not issues:
            return "📋 No hay issues abiertos en este momento."
        
        message = "📋 **Issues Abiertos:**\n\n"
        for issue in issues:
            labels_str = ", ".join(issue.labels) if issue.labels else "sin etiquetas"
            message += (
                f"**#{issue.number}** - {issue.title}\n"
                f"   👤 {issue.author} | 🏷️ {labels_str}\n"
                f"   🔗 {issue.url}\n\n"
            )
        return message
    
    def format_prs_message(self, prs: List[PullRequest]) -> str:
        """Format pull requests list for Telegram message."""
        if not prs:
            return "🔀 No hay pull requests abiertos en este momento."
        
        message = "🔀 **Pull Requests Abiertos:**\n\n"
        for pr in prs:
            message += (
                f"**#{pr.number}** - {pr.title}\n"
                f"   👤 {pr.author}\n"
                f"   🌿 {pr.head_branch} → {pr.base_branch}\n"
                f"   🔗 {pr.url}\n\n"
            )
        return message
    
    def format_commits_message(self, commits: List[Commit]) -> str:
        """Format commits list for Telegram message."""
        if not commits:
            return "📝 No hay commits recientes."
        
        message = "📝 **Commits Recientes:**\n\n"
        for commit in commits:
            message += (
                f"**{commit.sha}** - {commit.message}\n"
                f"   👤 {commit.author} | 📅 {commit.date[:10]}\n\n"
            )
        return message
    
    def format_repo_status(self) -> str:
        """Format repository status for Telegram message."""
        info = self.get_repo_info()
        if not info:
            return "❌ No se pudo obtener información del repositorio."
        
        return (
            f"📊 **Estado del Repositorio**\n\n"
            f"📁 **{info['full_name']}**\n"
            f"📝 {info['description']}\n\n"
            f"⭐ Estrellas: {info['stars']}\n"
            f"🔀 Forks: {info['forks']}\n"
            f"📋 Issues abiertos: {info['open_issues']}\n"
            f"🌿 Rama principal: {info['default_branch']}\n"
            f"💻 Lenguaje: {info['language']}\n\n"
            f"🔗 {info['url']}"
        )
