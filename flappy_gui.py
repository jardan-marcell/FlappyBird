from tkinter import *
from PIL import Image, ImageTk

from flappy_agent import FlappyAgent
from flappy_env import Environment


class FlappyGUI:
    def __init__(self, agent: FlappyAgent, n_iterations, env, env_scaler=10, train_update_interval=50,
                 test_update_interval=200):
        self.env = env
        self.state = self.env.reset()
        self.observation = None

        self.env_scaler = env_scaler
        self.train_update_interval = train_update_interval
        self.test_update_interval = test_update_interval
        self.draw_epoch_interval = 500
        self.print_epoch_interval = 100

        self.agent = agent

        self.test = False
        self.n_iterations = n_iterations
        self.iteration = 0
        self.epoch = 0
        self.epoch_iteration = 0
        self.epoch_reward_sum = 0
        self.best_epoch_reward_sum = -1

        self.window = Tk()
        self.window.title("Flappy bird")

        self.canvas = Canvas(self.window, width=self.env.map_size.x * env_scaler,
                             height=self.env.map_size.y * env_scaler,
                             borderwidth=0,
                             highlightthickness=0, bg="gray")
        self.canvas.grid(column=0, row=1, columnspan=40)

        background_img = (Image.open("sprites/background.png"))
        bg_w, bg_h = background_img.size
        background_img = background_img.resize((int(bg_w * ((self.env.map_size.y * env_scaler) / bg_h)),
                                               self.env.map_size.y * env_scaler), Image.NEAREST)
        self.background_img = ImageTk.PhotoImage(background_img)
        self.background_draw_ids = []
        bg_pix = 0
        while bg_pix < (self.env.map_size.x * env_scaler):
            self.background_draw_ids.append(self.canvas.create_image(bg_pix, 0, anchor=NW, image=self.background_img))
            bg_pix += self.background_img.width()

        self.bird_img = None
        self.bird_draw_id = None
        self.lower_tube_img = None
        self.upper_tube_img = None
        self.lower_tube1_draw_id = None
        self.upper_tube1_draw_id = None
        self.lower_tube2_draw_id = None
        self.upper_tube2_draw_id = None

        self.window.after(1000, self.loop())
        self.window.mainloop()

    def draw(self):
        # self.canvas.delete('all')
        info = self.observation[3]
        bird = info['bird']
        bird_x = bird['pos'].x * self.env_scaler
        bird_y = bird['pos'].y * self.env_scaler
        bird_size = bird['size'] * self.env_scaler
        tubes = info['tubes']

        if self.bird_draw_id is None:
            bird_img = (Image.open("sprites/bird.png"))
            bird_img = bird_img.resize((bird_size, bird_size), Image.NEAREST)
            self.bird_img = ImageTk.PhotoImage(bird_img)
            self.bird_draw_id = self.canvas.create_image(bird_x - (bird_size // 2),
                                                         bird_y + (bird_size // 4),
                                                         anchor=NW,
                                                         image=self.bird_img)

            upper_tube_img = (Image.open("sprites/upper_tube.png"))
            upper_tube_img = upper_tube_img.resize((tubes['width'] * self.env_scaler, self.env.map_size.y * self.env_scaler), Image.NEAREST)
            lower_tube_img = (Image.open("sprites/lower_tube.png"))
            lower_tube_img = lower_tube_img.resize((tubes['width'] * self.env_scaler, self.env.map_size.y * self.env_scaler), Image.NEAREST)
            self.upper_tube_img = ImageTk.PhotoImage(upper_tube_img)
            self.lower_tube_img = ImageTk.PhotoImage(lower_tube_img)

            # Create tube drawings based on the loaded images:
            self.upper_tube1_draw_id = self.canvas.create_image(self.env.map_size.x * 2, self.env.map_size.y * 2,
                                                                image=self.upper_tube_img, anchor=NW)
            self.lower_tube1_draw_id = self.canvas.create_image(self.env.map_size.x * 2, self.env.map_size.y * 2,
                                                                image=self.lower_tube_img, anchor=NW)
            self.upper_tube2_draw_id = self.canvas.create_image(self.env.map_size.x * 2, self.env.map_size.y * 2,
                                                                image=self.upper_tube_img, anchor=NW)
            self.lower_tube2_draw_id = self.canvas.create_image(self.env.map_size.x * 2, self.env.map_size.y * 2,
                                                                image=self.lower_tube_img, anchor=NW)

            # Hide all tubes initially:
            self.canvas.itemconfig(self.upper_tube1_draw_id, state='hidden')
            self.canvas.itemconfig(self.lower_tube1_draw_id, state='hidden')
            self.canvas.itemconfig(self.upper_tube2_draw_id, state='hidden')
            self.canvas.itemconfig(self.lower_tube2_draw_id, state='hidden')

        # Move the bird into position:
        self.canvas.moveto(self.bird_draw_id, bird_x - (bird_size // 2), bird_y - (bird_size // 2))

        # Unhide existing tubes and move them into position (show the next 2 tubes only):
        # TODO: code repetition is ugly, fix when u have time to spare
        if len(tubes['list']) > 0:
            self.canvas.itemconfig(self.upper_tube1_draw_id, state='normal')
            self.canvas.itemconfig(self.lower_tube1_draw_id, state='normal')
            self.canvas.moveto(self.upper_tube1_draw_id,
                               tubes['list'][0][0] * self.env_scaler,
                               (tubes['list'][0][1] * self.env_scaler) - (self.upper_tube_img.height()))
            self.canvas.moveto(self.lower_tube1_draw_id,
                               tubes['list'][0][0] * self.env_scaler,
                               ((tubes['list'][0][1] + tubes['gapsize']) * self.env_scaler))
        else:
            self.canvas.itemconfig(self.upper_tube1_draw_id, state='hidden')
            self.canvas.itemconfig(self.lower_tube1_draw_id, state='hidden')

        if len(tubes['list']) > 1:
            self.canvas.itemconfig(self.upper_tube2_draw_id, state='normal')
            self.canvas.itemconfig(self.lower_tube2_draw_id, state='normal')
            self.canvas.moveto(self.upper_tube2_draw_id,
                               tubes['list'][1][0] * self.env_scaler,
                               (tubes['list'][1][1] * self.env_scaler) - (self.upper_tube_img.height()))
            self.canvas.moveto(self.lower_tube2_draw_id,
                               tubes['list'][1][0] * self.env_scaler,
                               ((tubes['list'][1][1] + tubes['gapsize']) * self.env_scaler))
        else:
            self.canvas.itemconfig(self.upper_tube2_draw_id, state='hidden')
            self.canvas.itemconfig(self.lower_tube2_draw_id, state='hidden')

    def loop(self):
        if not self.test:
            action = self.agent.step(self.state)
            self.observation = self.env.step(action)
            next_state, reward, done, info = self.observation
            self.agent.learn(self.state, action, next_state, reward)

            self.state = next_state

            self.epoch_iteration += 1
            self.epoch_reward_sum += reward
            self.iteration += 1

            if (self.epoch % self.draw_epoch_interval) == 0:
                self.draw()
                call_latency = self.train_update_interval
            elif self.iteration < self.n_iterations:
                call_latency = 0
            else:
                self.test = True
                self.agent.train_end()
                call_latency = self.test_update_interval

            if done or self.iteration >= self.n_iterations:
                if (self.epoch % self.print_epoch_interval) == 0 or self.iteration >= self.n_iterations:
                    print('\nEpoch:', self.epoch)
                    print('Iteration: {} ({:.02f}%)'.format(self.iteration, 100 * self.iteration / self.n_iterations))
                    print('Aggregate reward:', self.epoch_reward_sum)

                self.agent.epoch_end(self.epoch_reward_sum)
                self.state = self.env.reset()
                self.epoch_reward_sum = 0
                self.epoch_iteration = 0
                self.epoch += 1

        else:
            action = self.agent.step(self.state)
            self.observation = self.env.step(action)
            next_state, reward, done, info = self.observation
            self.state = next_state

            self.epoch_iteration += 1
            self.epoch_reward_sum += reward

            if done:
                print('\nAggregate test reward:', self.epoch_reward_sum)
                self.state = self.env.reset()
                self.epoch_reward_sum = 0
                self.epoch_iteration = 0

            self.draw()
            call_latency = self.test_update_interval

        self.window.after(call_latency, self.loop)


if __name__ == '__main__':
    env_scaler = 10
    env = Environment()

    n_iterations = int(2e5)

    agent = FlappyAgent(observation_space_size=env.observation_space_size,
                        action_space=env.action_space,
                        n_iterations=n_iterations)
    gui = FlappyGUI(agent=agent,
                    n_iterations=n_iterations,
                    env=env,
                    env_scaler=env_scaler,
                    train_update_interval=25,
                    test_update_interval=50)
