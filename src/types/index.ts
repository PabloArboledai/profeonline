export interface IAgent {
  id: string;
  name: string;
  description: string;
  icon: string;
  status: 'active' | 'inactive' | 'configuring';
  repository: string;
  telegramChatId: string;
  events: GitHubEvent[];
  commands: ICommand[];
  createdAt: string;
  lastActivity?: string;
  messagesProcessed: number;
}

export type GitHubEvent =
  | 'push'
  | 'pull_request'
  | 'issues'
  | 'issue_comment'
  | 'release'
  | 'workflow_run'
  | 'star'
  | 'fork';

export interface ICommand {
  id: string;
  name: string;
  description: string;
  trigger: string;
  action: CommandAction;
  enabled: boolean;
}

export type CommandAction =
  | 'create_issue'
  | 'list_issues'
  | 'list_prs'
  | 'merge_pr'
  | 'close_issue'
  | 'add_label'
  | 'run_workflow'
  | 'get_status';

export interface INotification {
  id: string;
  agentId: string;
  type: GitHubEvent;
  title: string;
  message: string;
  repository: string;
  timestamp: string;
  read: boolean;
  url?: string;
}

export interface IRepository {
  id: string;
  name: string;
  fullName: string;
  description: string;
  url: string;
  stars: number;
  forks: number;
  openIssues: number;
  language: string;
  isPrivate: boolean;
}

export interface ITelegramChat {
  id: string;
  chatId: string;
  chatType: 'private' | 'group' | 'supergroup' | 'channel';
  title: string;
  connectedAt: string;
}

export interface IUser {
  id: string;
  name: string;
  email: string;
  avatar: string;
  githubUsername: string;
  telegramUsername?: string;
  agents: IAgent[];
  repositories: IRepository[];
}

export interface IActivityLog {
  id: string;
  agentId: string;
  action: string;
  details: string;
  timestamp: string;
  success: boolean;
}

export interface IIntegration {
  id: string;
  name: string;
  type: 'github' | 'telegram';
  status: 'connected' | 'disconnected' | 'error';
  connectedAt?: string;
  details?: Record<string, string>;
}
