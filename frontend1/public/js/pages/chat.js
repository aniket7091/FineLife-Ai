window.renderChat = async function(container) {
  const wrapper = document.createElement('div');
  wrapper.style.display = 'flex';
  wrapper.style.flexDirection = 'column';
  wrapper.style.height = 'calc(100vh - 120px)';

  // Customer Selector Bar
  const selectorBar = document.createElement('div');
  
  const renderSelectors = () => {
    utils.renderCustomerDropdown(selectorBar, resetChat);
  };
  wrapper.appendChild(selectorBar);

  // Chat Container
  const chatContainer = document.createElement('div');
  chatContainer.className = 'glass-card';
  chatContainer.style.flex = '1';
  chatContainer.style.display = 'flex';
  chatContainer.style.flexDirection = 'column';
  chatContainer.style.padding = '0';
  chatContainer.style.overflow = 'hidden';

  // Chat Header
  const chatHeader = document.createElement('div');
  chatHeader.style.padding = '16px';
  chatHeader.style.borderBottom = '1px solid var(--border-color)';
  chatHeader.style.display = 'flex';
  chatHeader.style.alignItems = 'center';
  chatHeader.style.gap = '16px';
  chatHeader.innerHTML = `
    <div style="width: 40px; height: 40px; border-radius: 12px; background: var(--accent); color: white; display: flex; align-items: center; justify-content: center;">
      <i data-lucide="bot"></i>
    </div>
    <div>
      <h4 style="font-size: 16px; font-weight: 700;">FinLife AI Agent</h4>
      <p style="font-size: 12px; color: var(--text-muted);" id="chat-status-text">Analyzing customer data...</p>
    </div>
    <div style="margin-left: auto; display: flex; gap: 8px; align-items: center; padding: 6px 12px; background: var(--success-bg); border-radius: 8px; border: 1px solid #a7f3d0;">
      <div class="pulse-dot"></div>
      <span style="font-size: 11px; font-weight: bold; color: var(--success);">Online</span>
    </div>
  `;
  chatContainer.appendChild(chatHeader);

  // Messages Area
  const messagesArea = document.createElement('div');
  messagesArea.style.flex = '1';
  messagesArea.style.overflowY = 'auto';
  messagesArea.style.padding = '24px';
  messagesArea.style.display = 'flex';
  messagesArea.style.flexDirection = 'column';
  messagesArea.style.gap = '24px';
  chatContainer.appendChild(messagesArea);

  // Input Area
  const inputArea = document.createElement('div');
  inputArea.style.padding = '16px';
  inputArea.style.borderTop = '1px solid var(--border-color)';
  inputArea.style.display = 'flex';
  inputArea.style.gap = '12px';
  
  const inputField = document.createElement('input');
  inputField.type = 'text';
  inputField.placeholder = 'Ask me anything about the customer...';
  inputField.style.flex = '1';
  inputField.style.height = '48px';
  inputField.style.padding = '0 20px';
  inputField.style.borderRadius = '12px';
  inputField.style.border = '1px solid var(--border-color)';
  inputField.style.background = 'var(--bg-color)';
  inputField.style.fontSize = '14px';
  inputField.style.outline = 'none';
  
  const sendBtn = document.createElement('button');
  sendBtn.style.width = '48px';
  sendBtn.style.height = '48px';
  sendBtn.style.borderRadius = '12px';
  sendBtn.style.background = 'var(--accent)';
  sendBtn.style.color = 'white';
  sendBtn.style.display = 'flex';
  sendBtn.style.alignItems = 'center';
  sendBtn.style.justifyContent = 'center';
  sendBtn.innerHTML = '<i data-lucide="send" style="width: 20px; height: 20px;"></i>';

  inputArea.appendChild(inputField);
  inputArea.appendChild(sendBtn);
  chatContainer.appendChild(inputArea);
  wrapper.appendChild(chatContainer);

  container.appendChild(wrapper);

  // Logic
  const appendMessage = (text, isUser = false, agentOutput = null, isHtml = false) => {
    const msgDiv = document.createElement('div');
    msgDiv.style.display = 'flex';
    msgDiv.style.gap = '12px';
    msgDiv.style.alignItems = 'flex-start';
    msgDiv.style.alignSelf = isUser ? 'flex-end' : 'flex-start';
    msgDiv.style.maxWidth = '85%';
    
    let avatarHtml = '';
    let bubbleHtml = '';

    if (!isUser) {
      avatarHtml = `
        <div style="width: 32px; height: 32px; border-radius: 12px; background: var(--accent); color: white; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 4px;">
          <i data-lucide="sparkles" style="width: 14px; height: 14px;"></i>
        </div>
      `;
    }

    let innerContent = '';
    if (isHtml) {
      innerContent = `<div style="font-size: 14px; line-height: 1.6; word-break: break-word;">${text}</div>`;
    } else {
      let formattedText = text.replace(/#/g, '').replace(/\*\*/g, '');
      formattedText = formattedText.replace(/\\n/g, '<br>').replace(/\n/g, '<br>');
      innerContent = `<div style="font-size: 14px; line-height: 1.6; word-break: break-word;">${formattedText}</div>`;
    }

    if (agentOutput) {
      innerContent += `
        <div style="margin-top: 16px; padding: 16px; background: var(--bg-color); border: 1px solid var(--border-color); border-radius: 12px;">
          <div style="display: flex; gap: 8px; align-items: center; margin-bottom: 12px; color: var(--warning);">
            <i data-lucide="sparkles" style="width: 14px; height: 14px;"></i>
            <span style="font-size: 10px; font-weight: bold; text-transform: uppercase; letter-spacing: 0.5px;">Agent Insights</span>
          </div>
          <div style="font-size: 12px; display: flex; flex-direction: column; gap: 8px;">
            <div style="display: flex;"><span style="width: 80px; color: var(--text-muted);">Event:</span> <strong>${agentOutput.event}</strong></div>
            <div style="display: flex;"><span style="width: 80px; color: var(--text-muted);">Product:</span> <strong style="color: var(--accent);">${agentOutput.product}</strong></div>
          </div>
        </div>
      `;
    }

    if (isUser) {
      bubbleHtml = `
        <div style="background: var(--accent); color: white; padding: 12px 16px; border-radius: 16px 16px 4px 16px; box-shadow: var(--shadow-sm);">
          ${innerContent}
        </div>
        <div style="width: 32px; height: 32px; border-radius: 12px; background: var(--text-main); color: white; display: flex; align-items: center; justify-content: center; flex-shrink: 0; margin-top: 4px;">
          <i data-lucide="user" style="width: 14px; height: 14px;"></i>
        </div>
      `;
    } else {
      bubbleHtml = `
        <div style="background: white; color: var(--text-main); border: 1px solid var(--border-color); padding: 12px 16px; border-radius: 16px 16px 16px 4px; box-shadow: var(--shadow-sm);">
          ${innerContent}
        </div>
      `;
    }

    msgDiv.innerHTML = isUser ? bubbleHtml : avatarHtml + bubbleHtml;
    messagesArea.appendChild(msgDiv);
    lucide.createIcons({ root: msgDiv });
    messagesArea.scrollTop = messagesArea.scrollHeight;
  };

  const resetChat = () => {
    messagesArea.innerHTML = '';
    const cust = window.appState.customers.find(c => c.id === window.appState.selectedCustomerId);
    if (cust) {
      document.getElementById('chat-status-text').innerText = `Analyzing: ${cust.name}`;
    }

    // Check if agent has already run for this customer and produced a proactive message
    const custId = window.appState.selectedCustomerId;
    const agentMsg = window.appState.lastAgentMessage && window.appState.lastAgentMessage[custId];

    if (agentMsg) {
      // Show proactive message from agent run as first bubble
      const agentResult = window.appState.lastAgentResult && window.appState.lastAgentResult[custId];
      const agentOutput = agentResult && agentResult.agent_outputs && agentResult.agent_outputs[0];
      appendMessage(agentMsg, false, agentOutput);
    } else {
      // Generic welcome message fallback
      const welcomeMessage = `
<div style="display: flex; flex-direction: column; gap: 12px;">
  <span style="font-size: 16px; font-weight: 700; color: var(--text-main); display: flex; align-items: center; gap: 8px;">
    <i data-lucide="hand-metal" style="width: 20px; height: 20px; color: var(--accent);"></i> Hello! I'm the FinLife AI Agent.
  </span>
  <span style="color: var(--text-muted); font-size: 14px;">I can analyze any customer's financial patterns, detect life events, and recommend SBI products.</span>
  
  <div style="margin-top: 8px; padding: 16px; background: var(--bg-color); border: 1px solid var(--border-color); border-radius: 12px; box-shadow: var(--shadow-sm);">
    <span style="font-size: 14px; font-weight: 600; color: var(--text-main); display: block; margin-bottom: 12px;">Select a customer above and ask me about:</span>
    <div style="display: flex; flex-direction: column; gap: 10px; font-size: 13px; color: var(--text-muted);">
      <div style="display: flex; gap: 10px; align-items: center;"><div style="background: var(--purple-bg); color: var(--purple); padding: 6px; border-radius: 8px;"><i data-lucide="activity" style="width: 14px; height: 14px;"></i></div> Life events detected in their transactions</div>
      <div style="display: flex; gap: 10px; align-items: center;"><div style="background: var(--success-bg); color: var(--success); padding: 6px; border-radius: 8px;"><i data-lucide="target" style="width: 14px; height: 14px;"></i></div> Product recommendations based on patterns</div>
      <div style="display: flex; gap: 10px; align-items: center;"><div style="background: var(--warning-bg); color: var(--warning); padding: 6px; border-radius: 8px;"><i data-lucide="pie-chart" style="width: 14px; height: 14px;"></i></div> Spending analysis and financial summary</div>
      <div style="display: flex; gap: 10px; align-items: center;"><div style="background: var(--accent-bg); color: var(--accent); padding: 6px; border-radius: 8px;"><i data-lucide="brain" style="width: 14px; height: 14px;"></i></div> AI reasoning behind my analysis</div>
    </div>
  </div>
</div>
    `.trim();
      appendMessage(welcomeMessage, false, null, true);
    }
  };

  const handleSend = async () => {
    const val = inputField.value.trim();
    if (!val) return;
    inputField.value = '';
    appendMessage(val, true);

    // Show typing
    const typingId = 'typing-' + Date.now();
    const typingDiv = document.createElement('div');
    typingDiv.id = typingId;
    typingDiv.style.display = 'flex';
    typingDiv.style.gap = '12px';
    typingDiv.style.alignItems = 'center';
    typingDiv.innerHTML = `
      <div style="width: 32px; height: 32px; border-radius: 12px; background: var(--accent); color: white; display: flex; align-items: center; justify-content: center; flex-shrink: 0;">
        <i data-lucide="sparkles" style="width: 14px; height: 14px;"></i>
      </div>
      <div style="background: white; border: 1px solid var(--border-color); padding: 12px 16px; border-radius: 16px 16px 16px 4px; color: var(--text-muted); font-size: 14px; font-weight: 500;">
        Thinking...
      </div>
    `;
    messagesArea.appendChild(typingDiv);
    lucide.createIcons({ root: typingDiv });
    messagesArea.scrollTop = messagesArea.scrollHeight;

    try {
      const res = await api.chatWithAgent(window.appState.selectedCustomerId, val);
      document.getElementById(typingId).remove();
      appendMessage(res.response, false, res.agent_output);
    } catch (e) {
      document.getElementById(typingId).remove();
      appendMessage('Sorry, I encountered an error. Please try again.', false);
    }
  };

  sendBtn.onclick = handleSend;
  inputField.onkeydown = (e) => { if (e.key === 'Enter') handleSend(); };

  renderSelectors();
  resetChat();
};
