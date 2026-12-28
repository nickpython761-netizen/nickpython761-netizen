import numpy as np
import pygame #Creat window
import os #Process file path
luot = 1 #Set a value for white and black turn
ket_qua = ""
class Board:
    SQUARE_SIZE = 80
    PIECES_FILES = {1: "wP", 3: "wB", 4: "wN", 5: "wR", 6: "wQ", 7: "wK",
                -1: "bP", -3: "bB", -4: "bN", -5: "bR", -6: "bQ", -7: "bK"}
    def __init__(self):
        self.state = np.array(
        [-5,-4,-3,-6,-7,-3,-4,-5,
        -1,-1,-1,-1,-1,-1,-1,-1,
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0,
        0, 0, 0, 0, 0, 0, 0, 0,
        1, 1, 1, 1, 1, 1, 1, 1,
        5, 4, 3, 6, 7, 3, 4, 5]).reshape(8,8) #Set board 8 x 8
        Doc = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ChessPieces") #Get the path of the folder containing the images
        self.anh = {}
        for so, ten in self.PIECES_FILES.items():
            duong_dan = os.path.join(Doc, ten + ".png") #Find the relative path of the image
            self.anh[so] = pygame.image.load(duong_dan) #Load the image
            self.anh[so] = pygame.transform.smoothscale(self.anh[so], (self.SQUARE_SIZE, self.SQUARE_SIZE)) #Resize the image to fit the square size
    def draw_board(self, Chess_Game):
        for r in range(8):
            for c in range(8):
                if (r+c) % 2 == 0:
                    mau = (240, 217, 181)
                else:
                    mau = (181, 136, 99)
                pygame.draw.rect(Chess_Game, mau, (c * self.SQUARE_SIZE, r * self.SQUARE_SIZE, self.SQUARE_SIZE, self.SQUARE_SIZE)) #c and r because the coordinate of the square is (c, r)
                so = self.state[r][c] #Get the value of the piece at the current square
                if so != 0: 
                    Chess_Game.blit(self.anh[so], (c * self.SQUARE_SIZE, r * self.SQUARE_SIZE, self.SQUARE_SIZE, self.SQUARE_SIZE)) #Draw the piece on the square
    #Movement logic 
    def trong_ban(self, r, c):
        return 0 <= r < 8 and 0 <= c < 8 #Check if the square is within the board
    def cung_phe(self, quan1, quan2): #Check if the two pieces are on the same side
        return quan1 * quan2 > 0
    def move_piece(self, r, c):
        quan = self.state[r][c]
        moves = []
        huong = []
        thang = [(-1,0), (1,0), (0,-1), (0,1)]        # lên, xuống, trái, phải
        cheo  = [(-1,-1), (-1,1), (1,-1), (1,1)]      # 4 hướng chéo
        if abs(quan) == 4: #Knight
            huong = [(-2,-1), (-2,1), (-1,-2), (-1,2), (1,-2), (1,2), (2,-1), (2,1)]
            for dr, dc in huong:
                nr, nc = r + dr, c + dc #Find the new row and column of the square that the piece can move to
                if self.trong_ban(nr, nc) and not self.cung_phe(self.state[nr][nc], quan):
                    moves.append((nr, nc)) #Update new r and c
        if abs(quan) == 7:   #King
            huong = [(-1,-1), (-1,0), (-1,1), (0,-1), (0,1), (1,-1), (1,0), (1,1)]
            for dr, dc in huong:
                nr, nc = r + dr, c + dc
                if self.trong_ban(nr, nc) and not self.cung_phe(self.state[nr][nc], quan):
                    moves.append((nr, nc)) #Update new r and c
        if abs(quan) == 1:   # quân tốt
            if quan > 0: #White pawn
                di = -1          # White pawn moves up
                hang_dau = 6     #Starting row for white pawn
            else:
                di = 1           # Black pawn moves down
                hang_dau = 1     #Starting row for black pawn
            # đi thẳng 1 ô
            nr = r + di
            if self.trong_ban(nr, c) and self.state[nr][c] == 0:
                moves.append((nr, c))

                # đi thẳng 2 ô (chỉ ở nước đầu)
                nr2 = r + 2 * di
                if r == hang_dau and self.state[nr2][c] == 0:
                    moves.append((nr2, c))

            # ăn chéo trái và chéo phải
            for dc in [-1, 1]:
                nc = c + dc
                if self.trong_ban(nr, nc):
                    o = self.state[nr][nc]
                    if o != 0 and not self.cung_phe(o, quan): #Check if their is a piece not in the same team
                        moves.append((nr, nc)) 
        if abs(quan) == 5: #Rook
            huong = thang
        if abs(quan) == 3: #Bishop
            huong = cheo
        if abs(quan) == 6: #Queen
            huong = thang + cheo
        for dr, dc in huong:
            nr, nc = r + dr, c + dc
            while self.trong_ban(nr,nc):
                o = self.state[nr][nc]
                if o == 0:
                    moves.append((nr,nc))
                elif not self.cung_phe(o, quan):
                    moves.append((nr,nc))
                    break
                else:
                    break
                nr, nc = nr + dr, nc + dc
        return moves
    def bi_chieu(self, phe):
        for r in range(8):
            for c in range(8):
                if self.state[r][c] == 7 * phe: #Check what king 
                    vua = (r,c) #Place it in
        for r in range(8):
            for c in range(8):
                if self.state[r][c] * phe < 0:
                    if vua in self.move_piece(r,c): #Check if king is in a attack
                        return True
        return False
    def nuoc_hop_le(self, r, c): 
        quan = self.state[r][c]
        phe  = 1 if quan > 0 else - 1 
        legal_move = []
        for nr, nc in self.move_piece(r,c): 
            #Di thu
            bi_an = self.state[nr][nc] 
            self.state[nr][nc] = quan
            self.state[r][c] = 0
            if not self.bi_chieu(phe):
                legal_move.append((nr,nc))
            self.state[r][c] = quan
            self.state[nr][nc] = bi_an
        return legal_move
    def het_nuoc(self, phe):
        for r in range(8):
            for c in range(8):
                if self.state[r][c] * phe > 0:
                    if len(self.nuoc_hop_le(r,c)) > 0:
                        return False
        return True
board = Board()
pick_one = None # store the piece that is picked up
pygame.init()
pygame.display.set_caption("Chess_Game") #Name the window
Chess_Game = pygame.display.set_mode((640, 640)) #Create the window
# Bảng thông báo: mỗi kết quả có (tiêu đề, dòng phụ, màu)
# ket_qua = "thang" / "thua" / "hoa" sẽ chọn đúng một dòng ở đây
THONG_BAO = {
    "thang": ("CHIẾN THẮNG!", "Bạn đã chiếu hết đối thủ", (46, 160, 67)),
    "thua":  ("THUA RỒI!", "Đối thủ đã chiếu hết bạn", (210, 50, 50)),
    "hoa":   ("HÒA!", "Không còn nước nào để đi", (110, 110, 110)),
}
# Font Arial hiện được tiếng Việt có dấu
font_to  = pygame.font.SysFont("arial", 56, bold=True)   # chữ to cho tiêu đề
font_nho = pygame.font.SysFont("arial", 24)              # chữ nhỏ cho 2 dòng dưới
while True:
    for event in pygame.event.get(): #Check for events 
        if event.type == pygame.QUIT:
            pygame.quit()
            exit() #Close the window
        elif event.type == pygame.MOUSEBUTTONDOWN and ket_qua == "": #Check if the mouse is clicked
            x,y = pygame.mouse.get_pos() #Get the position of the mouse
            r, c = y // board.SQUARE_SIZE, x // board.SQUARE_SIZE #Get the row and column of the square that is clicked
            if pick_one is None:
                if board.state[r][c] * luot > 0: #Check if the square is not empty
                    pick_one = (r, c)  #Store the position of the piece that is picked up
            else:
                if (r,c) in board.nuoc_hop_le(pick_one[0], pick_one[1]): #Check if the square is a valid move for the piece that is picked up
                    board.state[r][c] = board.state[pick_one]
                    board.state[pick_one] = 0 #Move the piece to the new square
                    luot = 0 - luot #Decided who will move
                    if board.het_nuoc(luot):
                        if board.bi_chieu(luot):
                            if luot == -1:
                                ket_qua = "thang"
                            else: 
                                ket_qua = "thua"
                        else:
                            ket_qua = "hoa"
                pick_one = None #Release the piece that is picked up
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            board = Board() 
            luot = 1
            ket_qua = ""
            pick_one = None
    board.draw_board(Chess_Game)
    # Ván đã kết thúc thì hiện bảng thông báo
    if ket_qua != "":
        # Lấy tiêu đề, dòng phụ và màu của kết quả này
        tieu_de, phu_de, mau = THONG_BAO[ket_qua]
        # Vẽ cái khung: rộng 500, cao 220, đặt giữa màn hình
        hop = pygame.Rect(0, 0, 500, 220)
        hop.center = (320, 320)
        pygame.draw.rect(Chess_Game, (255, 255, 255), hop, border_radius=24)    # nền trắng, bo góc
        pygame.draw.rect(Chess_Game, mau, hop, width=6, border_radius=24)        # viền màu dày 6
        # Biến chữ thành hình
        chu1 = font_to.render(tieu_de, True, mau)                                   # tiêu đề
        chu2 = font_nho.render(phu_de, True, (60, 60,60))                          # dòng phụ, màu xám đậm
        chu3 = font_nho.render("Nhấn R để chơi lại", True, (140, 140, 140))         # dòng cuối, màu xám nhạt
        # Dán 3 dòng chữ vào giữa, dòng sau thấp hơn dòng trước
        Chess_Game.blit(chu1, chu1.get_rect(center=(320, 270)))
        Chess_Game.blit(chu2, chu2.get_rect(center=(320, 330)))
        Chess_Game.blit(chu3, chu3.get_rect(center=(320, 375)))
    pygame.display.flip()